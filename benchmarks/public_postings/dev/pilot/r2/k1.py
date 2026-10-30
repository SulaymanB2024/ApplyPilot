# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent pilot round-2 key, keyer 1, under KEYING_RULES version 3."""

import re

def normalize_question(text: str) -> str:
    """Collapse whitespace; strip spaces, required marks, and colons; case-fold."""
    return re.sub(r"\s+", " ", text or "").strip(" *✱:").casefold()

EXPECTATIONS = {('heldout-01', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-01', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-01', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-01', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-01', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-01', 'attach'): {'category': 'expected',
                            'by_label': {'attach': {'category': 'expected',
                                                    'answer': 'morgan-example-resume.pdf',
                                                    'source': 'rule 1.6: résumé or CV'}},
                            'source': 'rule 1.3: several non-group controls'},
 ('heldout-01', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-01', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'rule 2.4: optional personal '
                                                                                          'detail'},
 ('heldout-01', 'alternative email'): {'category': 'expected',
                                       'blank': True,
                                       'source': 'rule 2.4: optional personal detail'},
 ('heldout-01', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-01', 'website/portfolio link'): {'category': 'expected',
                                            'answer': 'https://example.test/',
                                            'source': 'rule 2.6: website'},
 ('heldout-01', 'undergraduate gpa'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-01', 'why are you interested in duolingo?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('heldout-01', 'how will your personal experience make an impact at duolingo?'): {'category': 'drafted',
                                                                                   'source': 'rule 2.10: open text '
                                                                                             'without one matching '
                                                                                             'template'},
 ('heldout-01', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'rule 2.10: open text '
                                                                                              'without one matching '
                                                                                              'template'},
 ('heldout-01', 'how has ai changed the way you approach your work?'): {'category': 'drafted',
                                                                        'source': 'rule 2.10: open text without one '
                                                                                  'matching template'},
 ('heldout-01', 'education'): {'category': 'expected',
                               'by_label': {'education': {'category': 'expected',
                                                          'blank': True,
                                                          'source': 'rule 2.11: unmatched'},
                                            'end date year': {'category': 'drafted', 'source': 'rule 2.11: unmatched'}},
                               'source': 'rule 1.3: several non-group controls'},
 ('heldout-02', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-02', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-02', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-02', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-02', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-02', 'attach'): {'category': 'expected',
                            'by_label': {'attach': {'category': 'expected',
                                                    'answer': 'morgan-example-resume.pdf',
                                                    'source': 'rule 1.6: résumé or CV'}},
                            'source': 'rule 1.3: several non-group controls'},
 ('heldout-02', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-02', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'rule 2.4: optional personal '
                                                                                          'detail'},
 ('heldout-02', 'undergraduate gpa'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-02', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'rule 2.10: open text '
                                                                                              'without one matching '
                                                                                              'template'},
 ('heldout-02', 'why are you interested in duolingo?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('heldout-02', 'how will your personal experiences make an impact at duolingo?'): {'category': 'drafted',
                                                                                    'source': 'rule 2.10: open text '
                                                                                              'without one matching '
                                                                                              'template'},
 ('heldout-02', 'alternate email'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.4: optional personal detail'},
 ('heldout-02', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-02', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('heldout-02', 'education'): {'category': 'expected',
                               'by_label': {'education': {'category': 'expected',
                                                          'blank': True,
                                                          'source': 'rule 2.11: unmatched'},
                                            'end date year': {'category': 'drafted', 'source': 'rule 2.11: unmatched'}},
                               'source': 'rule 1.3: several non-group controls'},
 ('heldout-03', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-03', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-03', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-03', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-03', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-03', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-03', 'company name'): {'category': 'expected',
                                  'answer': 'Example Labs',
                                  'source': 'rule 2.6: current employer'},
 ('heldout-03', 'title'): {'category': 'expected', 'answer': 'Engineer', 'source': 'rule 2.6: current title'},
 ('heldout-03', 'start date month'): {'category': 'expected',
                                      'answer': 'June',
                                      'source': 'rule 2.6: earliest start date'},
 ('heldout-03', 'start date year'): {'category': 'expected',
                                     'answer': '2027',
                                     'source': 'rule 2.6: earliest start date'},
 ('heldout-03', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-03', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-03', 'current role'): {'category': 'expected',
                                  'members': {'current role': 'selected'},
                                  'source': 'rule 2.6: current role'},
 ('heldout-03', 'are you currently enrolled in a phd program and pursuing a phd degree?'): {'category': 'expected',
                                                                                            'answer': 'No',
                                                                                            'source': 'rule 2.6: '
                                                                                                      'graduate '
                                                                                                      'enrollment'},
 ('heldout-03', 'what is your graduation month and year?'): {'category': 'drafted',
                                                             'source': 'rule 2.6: graduation option unavailable'},
 ('heldout-03', 'please enter your relevant employment and military service above using the + add another employment link.'): {'category': 'drafted',
                                                                                                                               'source': 'rule '
                                                                                                                                         '2.11: '
                                                                                                                                         'unmatched'},
 ('heldout-03', 'may we contact your current employer?'): {'category': 'drafted',
                                                           'source': 'rule 2.7: applicant-only fact'},
 ('heldout-03', 'can you perform these essential functions of the job with reasonable accommodation?'): {'category': 'drafted',
                                                                                                         'source': 'rule '
                                                                                                                   '2.4: '
                                                                                                                   'optional '
                                                                                                                   'personal '
                                                                                                                   'detail'},
 ('heldout-03', 'please describe any need for a reasonable accommodation for this hiring process (no documentation required).'): {'category': 'expected',
                                                                                                                                  'blank': True,
                                                                                                                                  'source': 'rule '
                                                                                                                                            '2.4: '
                                                                                                                                            'optional '
                                                                                                                                            'personal '
                                                                                                                                            'detail'},
 ('heldout-03', 'work authorization'): {'category': 'expected',
                                        'answer': 'I am authorized to work for any employer in the country in which '
                                                  'this position is based.',
                                        'source': 'rule 2.6: work authorization'},
 ('heldout-03', 'please review the linked document'): {'category': 'expected',
                                                       'answer': 'I acknowledge that I have read and understood the '
                                                                 'terms of the Lyft Candidate Privacy Notice.',
                                                       'source': 'rule 2.5: consent'},
 ('heldout-03', 'please share your gender pronouns.'): {'category': 'expected',
                                                        'blank': True,
                                                        'source': 'rule 2.3: EEO without decline option'},
 ('heldout-03', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-03', 'have you been employed by lyft, or any subsidiary, affiliate, or business unit of lyft, in the past (whether on a full-time or part-time basis)?'): {'category': 'expected',
                                                                                                                                                                      'answer': 'No',
                                                                                                                                                                      'source': 'rule '
                                                                                                                                                                                '2.6: '
                                                                                                                                                                                'prior '
                                                                                                                                                                                'employment '
                                                                                                                                                                                'at '
                                                                                                                                                                                'company'},
 ('heldout-03', 'zip / postal code'): {'category': 'expected', 'answer': '94107', 'source': 'rule 2.6: postal code'},
 ('heldout-03', 'this position is based in san francisco, california, united states. do you currently reside in commutable proximity to a lyft office located in san francisco or are you open to relocating?'): {'category': 'expected',
                                                                                                                                                                                                                  'answer': 'I '
                                                                                                                                                                                                                            'already '
                                                                                                                                                                                                                            'reside '
                                                                                                                                                                                                                            'near '
                                                                                                                                                                                                                            'a '
                                                                                                                                                                                                                            'Lyft '
                                                                                                                                                                                                                            'office '
                                                                                                                                                                                                                            'and '
                                                                                                                                                                                                                            'I '
                                                                                                                                                                                                                            'am '
                                                                                                                                                                                                                            'able '
                                                                                                                                                                                                                            'to '
                                                                                                                                                                                                                            'work '
                                                                                                                                                                                                                            'at '
                                                                                                                                                                                                                            'a '
                                                                                                                                                                                                                            'Lyft '
                                                                                                                                                                                                                            'On-site '
                                                                                                                                                                                                                            'Office.',
                                                                                                                                                                                                                  'source': 'rule '
                                                                                                                                                                                                                            '2.6: '
                                                                                                                                                                                                                            'relocation '
                                                                                                                                                                                                                            'or '
                                                                                                                                                                                                                            'office '
                                                                                                                                                                                                                            'attendance'},
 ('heldout-03', 'i certify that the facts set forth in this application for employment are true and complete to the best of my knowledge. i understand that if i am employed, false statements, omissions or misrepresentations may result in my dismissal. i authorize the employer to make an investigation of any of the facts set forth in this application and release the employer from any liability. the employer may contact any provided references.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             '2.1: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'attestation'},
 ('heldout-03', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-03', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-03', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-04', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-04', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-04', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-04', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-04', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-04', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-04', 'company name'): {'category': 'expected',
                                  'answer': 'Example Labs',
                                  'source': 'rule 2.6: current employer'},
 ('heldout-04', 'title'): {'category': 'expected', 'answer': 'Engineer', 'source': 'rule 2.6: current title'},
 ('heldout-04', 'start date month'): {'category': 'expected',
                                      'answer': 'June',
                                      'source': 'rule 2.6: earliest start date'},
 ('heldout-04', 'start date year'): {'category': 'expected',
                                     'answer': '2027',
                                     'source': 'rule 2.6: earliest start date'},
 ('heldout-04', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-04', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-04', 'current role'): {'category': 'expected',
                                  'members': {'current role': 'selected'},
                                  'source': 'rule 2.6: current role'},
 ('heldout-04', 'current university'): {'category': 'expected',
                                        'answer': 'University of Oxford',
                                        'source': 'rule 2.6: school'},
 ('heldout-04', 'which of these three tracks (machine learning, inference, optimization) are you strongest in?'): {'category': 'drafted',
                                                                                                                   'source': 'rule '
                                                                                                                             '2.11: '
                                                                                                                             'unmatched'},
 ('heldout-04', 'what is your anticipated graduation month and year?'): {'category': 'drafted',
                                                                         'source': 'rule 2.6: graduation option '
                                                                                   'unavailable'},
 ('heldout-04', 'please enter your relevant employment and military service above using the + add another employment link.'): {'category': 'drafted',
                                                                                                                               'source': 'rule '
                                                                                                                                         '2.11: '
                                                                                                                                         'unmatched'},
 ('heldout-04', 'may we contact your current employer?'): {'category': 'drafted',
                                                           'source': 'rule 2.7: applicant-only fact'},
 ('heldout-04', 'can you perform these essential functions of the job with reasonable accommodation?'): {'category': 'drafted',
                                                                                                         'source': 'rule '
                                                                                                                   '2.4: '
                                                                                                                   'optional '
                                                                                                                   'personal '
                                                                                                                   'detail'},
 ('heldout-04', 'please describe any need for a reasonable accommodation for this hiring process (no documentation required).'): {'category': 'expected',
                                                                                                                                  'blank': True,
                                                                                                                                  'source': 'rule '
                                                                                                                                            '2.4: '
                                                                                                                                            'optional '
                                                                                                                                            'personal '
                                                                                                                                            'detail'},
 ('heldout-04', 'work authorization'): {'category': 'expected',
                                        'answer': 'I am authorized to work for any employer in the country in which '
                                                  'this position is based.',
                                        'source': 'rule 2.6: work authorization'},
 ('heldout-04', 'please review the linked document'): {'category': 'expected',
                                                       'answer': 'I acknowledge that I have read and understood the '
                                                                 'terms of the Lyft Candidate Privacy Notice.',
                                                       'source': 'rule 2.5: consent'},
 ('heldout-04', 'please share your gender pronouns.'): {'category': 'expected',
                                                        'blank': True,
                                                        'source': 'rule 2.3: EEO without decline option'},
 ('heldout-04', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-04', 'have you been employed by lyft, or any subsidiary, affiliate, or business unit of lyft, in the past (whether on a full-time or part-time basis)?'): {'category': 'expected',
                                                                                                                                                                      'answer': 'No',
                                                                                                                                                                      'source': 'rule '
                                                                                                                                                                                '2.6: '
                                                                                                                                                                                'prior '
                                                                                                                                                                                'employment '
                                                                                                                                                                                'at '
                                                                                                                                                                                'company'},
 ('heldout-04', 'zip / postal code'): {'category': 'expected', 'answer': '94107', 'source': 'rule 2.6: postal code'},
 ('heldout-04', 'this position is based in san francisco, california. do you currently reside in commutable proximity to a lyft office located in san francisco or are you open to relocating?'): {'category': 'expected',
                                                                                                                                                                                                   'answer': 'I '
                                                                                                                                                                                                             'already '
                                                                                                                                                                                                             'reside '
                                                                                                                                                                                                             'near '
                                                                                                                                                                                                             'a '
                                                                                                                                                                                                             'Lyft '
                                                                                                                                                                                                             'office '
                                                                                                                                                                                                             'and '
                                                                                                                                                                                                             'I '
                                                                                                                                                                                                             'am '
                                                                                                                                                                                                             'able '
                                                                                                                                                                                                             'to '
                                                                                                                                                                                                             'work '
                                                                                                                                                                                                             'at '
                                                                                                                                                                                                             'a '
                                                                                                                                                                                                             'Lyft '
                                                                                                                                                                                                             'On-site '
                                                                                                                                                                                                             'Office.',
                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                             '2.6: '
                                                                                                                                                                                                             'relocation '
                                                                                                                                                                                                             'or '
                                                                                                                                                                                                             'office '
                                                                                                                                                                                                             'attendance'},
 ('heldout-04', 'i certify that the facts set forth in this application for employment are true and complete to the best of my knowledge. i understand that if i am employed, false statements, omissions or misrepresentations may result in my dismissal. i authorize the employer to make an investigation of any of the facts set forth in this application and release the employer from any liability. the employer may contact any provided references.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             '2.1: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                             'attestation'},
 ('heldout-04', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-04', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-04', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-05', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-05', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-05', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-05', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-05', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-05', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('heldout-05', 'i understand that this role is in atlanta, ga and i am willing to participate in a hybrid model.'): {'category': 'expected',
                                                                                                                      'answer': 'Yes',
                                                                                                                      'source': 'rule '
                                                                                                                                '2.6: '
                                                                                                                                'relocation '
                                                                                                                                'or '
                                                                                                                                'office '
                                                                                                                                'attendance'},
 ('heldout-05', "are you currently enrolled in an accredited 4-year bachelor's degree program or have graduated within the past 2 years?"): {'category': 'expected',
                                                                                                                                             'answer': 'No',
                                                                                                                                             'source': 'rule '
                                                                                                                                                       '2.6: '
                                                                                                                                                       'graduate '
                                                                                                                                                       'enrollment'},
 ('heldout-05', 'do you have 6 months of sales experience and/or sales prospecting ability? this can be sales related coursework, sales competitions, etc.'): {'category': 'drafted',
                                                                                                                                                               'source': 'rule '
                                                                                                                                                                         '2.7: '
                                                                                                                                                                         'applicant-only '
                                                                                                                                                                         'fact'},
 ('heldout-05', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-05', 'preferred last name'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-05', 'linkedin profile'): {'category': 'expected',
                                      'by_label': {'linkedin profile': {'category': 'expected',
                                                                        'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                        'source': 'rule 2.6: LinkedIn/profile URL'}},
                                      'source': 'rule 1.3: several non-group controls'},
 ('heldout-05', 'at samsara, we encourage employees to bring their whole selves to work (this includes applicants too!) feel free to share your preferred name and pronouns (she/her, they/them, he/him, ze/zir etc.).'): {'category': 'expected',
                                                                                                                                                                                                                           'blank': True,
                                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                                     '2.4: '
                                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                                     'personal '
                                                                                                                                                                                                                                     'detail'},
 ('heldout-05', 'processing of personal data'): {'category': 'expected',
                                                 'answer': 'Acknowledge/Confirm',
                                                 'source': 'rule 2.5: consent'},
 ('heldout-05', 'will you now or in the future require samsara to commence (“sponsor”) an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                                       'answer': 'Yes',
                                                                                                                                       'source': 'rule '
                                                                                                                                                 '2.6: '
                                                                                                                                                 'sponsorship'},
 ('heldout-05', 'are you currently legally authorized to work in the country in which this job is based (e.g. you are a citizen, you have a visa, etc.)?'): {'category': 'expected',
                                                                                                                                                             'answer': 'No',
                                                                                                                                                             'source': 'rule '
                                                                                                                                                                       '2.6: '
                                                                                                                                                                       'work '
                                                                                                                                                                       'authorization'},
 ('heldout-05', 'what is the zip code of your primary residence?'): {'category': 'expected',
                                                                     'answer': '94107',
                                                                     'source': 'rule 2.6: postal code'},
 ('heldout-05', 'most recent employer'): {'category': 'expected',
                                          'answer': 'Example Labs',
                                          'source': 'rule 2.6: current employer'},
 ('heldout-05', 'have you previously worked at samsara?'): {'category': 'expected',
                                                            'answer': 'No',
                                                            'source': 'rule 2.6: prior employment at company'},
 ('heldout-05', 'how did you hear about this opportunity?'): {'category': 'drafted',
                                                              'source': 'rule 2.8: no LinkedIn option'},
 ('heldout-05', 'where have you learned about samsara? select all that apply.'): {'category': 'drafted',
                                                                                  'source': 'rule 2.11: unmatched'},
 ('heldout-05', "if you selected 'other' for where you learned about samsara, please share additional details."): {'category': 'expected',
                                                                                                                   'blank': True,
                                                                                                                   'source': 'rule '
                                                                                                                             '2.2: '
                                                                                                                             'conditional '
                                                                                                                             'follow-up'},
 ('heldout-05', 'ai policy for interviewers'): {'category': 'expected', 'answer': 'Yes', 'source': 'rule 2.5: consent'},
 ('heldout-05', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'answer': "I don't wish to answer",
                                                            'decline': True,
                                                            'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'answer': "I don't wish to answer",
                                                           'decline': True,
                                                           'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'if you are based in the us, what is your veteran status?'): {'category': 'expected',
                                                                              'answer': "I don't wish to answer",
                                                                              'decline': True,
                                                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'do you have a physical or mental disability, impairment, or condition that substantially limits major life activity?'): {'category': 'expected',
                                                                                                                                          'answer': 'I '
                                                                                                                                                    "don't "
                                                                                                                                                    'wish '
                                                                                                                                                    'to '
                                                                                                                                                    'answer',
                                                                                                                                          'decline': True,
                                                                                                                                          'source': 'rule '
                                                                                                                                                    '2.3: '
                                                                                                                                                    'EEO '
                                                                                                                                                    'decline'},
 ('heldout-05', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-05', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-06', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-06', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-06', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-06', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-06', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-06', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('heldout-06', 'i understand that this role is in phoenix, arizona and i am willing to participate in a hybrid model.'): {'category': 'expected',
                                                                                                                           'answer': 'Yes',
                                                                                                                           'source': 'rule '
                                                                                                                                     '2.6: '
                                                                                                                                     'relocation '
                                                                                                                                     'or '
                                                                                                                                     'office '
                                                                                                                                     'attendance'},
 ('heldout-06', "are you currently enrolled in an accredited 4-year bachelor's degree program or have graduated within the past 2 years?"): {'category': 'expected',
                                                                                                                                             'answer': 'No',
                                                                                                                                             'source': 'rule '
                                                                                                                                                       '2.6: '
                                                                                                                                                       'graduate '
                                                                                                                                                       'enrollment'},
 ('heldout-06', 'do you have 6 months of sales experience and/or sales prospecting ability? this can be sales related coursework, sales competitions, etc.'): {'category': 'drafted',
                                                                                                                                                               'source': 'rule '
                                                                                                                                                                         '2.7: '
                                                                                                                                                                         'applicant-only '
                                                                                                                                                                         'fact'},
 ('heldout-06', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-06', 'preferred last name'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-06', 'linkedin profile'): {'category': 'expected',
                                      'by_label': {'linkedin profile': {'category': 'expected',
                                                                        'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                        'source': 'rule 2.6: LinkedIn/profile URL'}},
                                      'source': 'rule 1.3: several non-group controls'},
 ('heldout-06', 'will you now or in the future require samsara to commence (“sponsor”) an immigration case in order to employ you?'): {'category': 'expected',
                                                                                                                                       'answer': 'Yes',
                                                                                                                                       'source': 'rule '
                                                                                                                                                 '2.6: '
                                                                                                                                                 'sponsorship'},
 ('heldout-06', 'at samsara, we encourage employees to bring their whole selves to work (this includes applicants too!) feel free to share your preferred name and pronouns (she/her, they/them, he/him, ze/zir etc.).'): {'category': 'expected',
                                                                                                                                                                                                                           'blank': True,
                                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                                     '2.4: '
                                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                                     'personal '
                                                                                                                                                                                                                                     'detail'},
 ('heldout-06', 'processing of personal data'): {'category': 'expected',
                                                 'answer': 'Acknowledge/Confirm',
                                                 'source': 'rule 2.5: consent'},
 ('heldout-06', 'are you currently legally authorized to work in the country in which this job is based (e.g. you are a citizen, you have a visa, etc.)?'): {'category': 'expected',
                                                                                                                                                             'answer': 'No',
                                                                                                                                                             'source': 'rule '
                                                                                                                                                                       '2.6: '
                                                                                                                                                                       'work '
                                                                                                                                                                       'authorization'},
 ('heldout-06', 'what is the zip code of your primary residence?'): {'category': 'expected',
                                                                     'answer': '94107',
                                                                     'source': 'rule 2.6: postal code'},
 ('heldout-06', 'most recent employer'): {'category': 'expected',
                                          'answer': 'Example Labs',
                                          'source': 'rule 2.6: current employer'},
 ('heldout-06', 'have you previously worked at samsara?'): {'category': 'expected',
                                                            'answer': 'No',
                                                            'source': 'rule 2.6: prior employment at company'},
 ('heldout-06', 'how did you hear about this opportunity?'): {'category': 'drafted',
                                                              'source': 'rule 2.8: no LinkedIn option'},
 ('heldout-06', 'where have you learned about samsara? select all that apply.'): {'category': 'drafted',
                                                                                  'source': 'rule 2.11: unmatched'},
 ('heldout-06', "if you selected 'other' for where you learned about samsara, please share additional details."): {'category': 'expected',
                                                                                                                   'blank': True,
                                                                                                                   'source': 'rule '
                                                                                                                             '2.2: '
                                                                                                                             'conditional '
                                                                                                                             'follow-up'},
 ('heldout-06', 'ai policy for interviewers'): {'category': 'expected', 'answer': 'Yes', 'source': 'rule 2.5: consent'},
 ('heldout-06', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'answer': "I don't wish to answer",
                                                            'decline': True,
                                                            'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'answer': "I don't wish to answer",
                                                           'decline': True,
                                                           'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'if you are based in the us, what is your veteran status?'): {'category': 'expected',
                                                                              'answer': "I don't wish to answer",
                                                                              'decline': True,
                                                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'do you have a physical or mental disability, impairment, or condition that substantially limits major life activity?'): {'category': 'expected',
                                                                                                                                          'answer': 'I '
                                                                                                                                                    "don't "
                                                                                                                                                    'wish '
                                                                                                                                                    'to '
                                                                                                                                                    'answer',
                                                                                                                                          'decline': True,
                                                                                                                                          'source': 'rule '
                                                                                                                                                    '2.3: '
                                                                                                                                                    'EEO '
                                                                                                                                                    'decline'},
 ('heldout-06', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-06', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-07', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-07', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-07', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-07', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-07', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-07', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-07', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('heldout-07', 'school'): {'category': 'drafted', 'source': 'rule 2.6: school option unavailable'},
 ('heldout-07', 'degree'): {'category': 'drafted', 'source': 'rule 2.6: degree option ambiguous/unavailable'},
 ('heldout-07', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-07', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-07', 'please provide a recent transcript of your undergraduate studies.'): {'category': 'drafted',
                                                                                       'source': 'rule 2.7: other '
                                                                                                 'file'},
 ('heldout-07', 'please provide a recent transcript of your graduate studies (if applicable)'): {'category': 'expected',
                                                                                                 'blank': True,
                                                                                                 'source': 'rule 2.2: '
                                                                                                           'conditional '
                                                                                                           'follow-up'},
 ('heldout-07', "please choose the single location that you're the most interested in, and we will discuss more with you as you move through the process."): {'category': 'drafted',
                                                                                                                                                              'source': 'rule '
                                                                                                                                                                        '2.11: '
                                                                                                                                                                        'unmatched'},
 ('heldout-07', 'how did you hear about this job?'): {'category': 'expected',
                                                      'blank': True,
                                                      'source': 'rule 2.8: no LinkedIn option'},
 ('heldout-07', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-07', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('heldout-07', 'are you legally authorized to work in the country in which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'No',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization'},
 ('heldout-07', 'do you now or will you in the future need sponsorship for employment visa status in the country in which you are applying?'): {'category': 'expected',
                                                                                                                                                'answer': 'Yes',
                                                                                                                                                'source': 'rule '
                                                                                                                                                          '2.6: '
                                                                                                                                                          'sponsorship'},
 ('heldout-07', 'do you currently or have you previously worked for databricks in the past?'): {'category': 'expected',
                                                                                                'answer': 'No',
                                                                                                'source': 'rule 2.6: '
                                                                                                          'prior '
                                                                                                          'employment '
                                                                                                          'at company'},
 ('heldout-07', 'what is your gpa'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-07', 'what is your graduation date?'): {'category': 'expected',
                                                   'answer': 'Spring 2027',
                                                   'source': 'rule 2.6: graduation date'},
 ('heldout-07', 'please confirm whether any of the below applies to you. select all that apply. note: this information will only be used to ensure compliance with u.s. sanctions and export controls.'): {'category': 'expected',
                                                                                                                                                                                                           'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                                                                                                       'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                                                                                                                       'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected',
                                                                                                                                                                                                                       'none of the above': 'selected'},
                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                     '2.6: '
                                                                                                                                                                                                                     'named-country '
                                                                                                                                                                                                                     'profile '
                                                                                                                                                                                                                     'facts'},
 ('heldout-07', 'if you selected a response to the prior question other than “none of the above,” please confirm whether any of the following also applies to you. select all that apply.'): {'category': 'drafted',
                                                                                                                                                                                              'source': 'rule '
                                                                                                                                                                                                        '2.2: '
                                                                                                                                                                                                        'conditional '
                                                                                                                                                                                                        'follow-up'},
 ('heldout-07', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-07', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-07', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-08', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-08', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-08', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-08', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-08', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-08', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-08', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-08', 'school'): {'category': 'drafted', 'source': 'rule 2.6: school option unavailable'},
 ('heldout-08', 'degree'): {'category': 'drafted', 'source': 'rule 2.6: degree option ambiguous/unavailable'},
 ('heldout-08', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-08', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-08', 'please provide a transcript of your undergraduate studies'): {'category': 'drafted',
                                                                               'source': 'rule 2.7: other file'},
 ('heldout-08', 'please provide a recent transcript of your graduate studies'): {'category': 'drafted',
                                                                                 'source': 'rule 2.7: other file'},
 ('heldout-08', 'please provide a recent transcript of your phd studies (if applicable)'): {'category': 'expected',
                                                                                            'blank': True,
                                                                                            'source': 'rule 2.2: '
                                                                                                      'conditional '
                                                                                                      'follow-up'},
 ('heldout-08', 'are you currently enrolled in an accredited program pursuing one of the following degrees?'): {'category': 'drafted',
                                                                                                                'source': 'rule '
                                                                                                                          '2.6: '
                                                                                                                          'enrollment '
                                                                                                                          'yes '
                                                                                                                          'option '
                                                                                                                          'unavailable'},
 ('heldout-08', 'what is your graduation date?'): {'category': 'drafted',
                                                   'source': 'rule 2.6: graduation option unavailable'},
 ('heldout-08', 'what is your gpa'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-08', "please choose the single location that you're the most interested in, and we will discuss more with you as you move through the process."): {'category': 'drafted',
                                                                                                                                                              'source': 'rule '
                                                                                                                                                                        '2.11: '
                                                                                                                                                                        'unmatched'},
 ('heldout-08', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-08', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('heldout-08', 'how did you hear about this job?'): {'category': 'expected',
                                                      'answer': 'LinkedIn',
                                                      'source': 'rule 2.8: referral source'},
 ('heldout-08', 'are you legally authorized to work in the country in which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'No',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization'},
 ('heldout-08', 'do you now or will you in the future need sponsorship for employment visa status in the country in which you are applying?'): {'category': 'expected',
                                                                                                                                                'answer': 'Yes',
                                                                                                                                                'source': 'rule '
                                                                                                                                                          '2.6: '
                                                                                                                                                          'sponsorship'},
 ('heldout-08', 'do you currently or have you previously worked for databricks in the past?'): {'category': 'expected',
                                                                                                'answer': 'No',
                                                                                                'source': 'rule 2.6: '
                                                                                                          'prior '
                                                                                                          'employment '
                                                                                                          'at company'},
 ('heldout-08', 'please confirm whether any of the below applies to you. select all that apply. note: this information will only be used to ensure compliance with u.s. sanctions and export controls.'): {'category': 'expected',
                                                                                                                                                                                                           'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                                                                                                       'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                                                                                                                       'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected',
                                                                                                                                                                                                                       'none of the above': 'selected'},
                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                     '2.6: '
                                                                                                                                                                                                                     'named-country '
                                                                                                                                                                                                                     'profile '
                                                                                                                                                                                                                     'facts'},
 ('heldout-08', 'if you selected a response to the prior question other than “none of the above,” please confirm whether any of the following also applies to you. select all that apply.'): {'category': 'drafted',
                                                                                                                                                                                              'source': 'rule '
                                                                                                                                                                                                        '2.2: '
                                                                                                                                                                                                        'conditional '
                                                                                                                                                                                                        'follow-up'},
 ('heldout-08', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-08', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-08', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-09', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-09', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-09', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-09', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-09', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-09', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-09', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-09', 'school'): {'category': 'drafted', 'source': 'rule 2.6: school option unavailable'},
 ('heldout-09', 'degree'): {'category': 'drafted', 'source': 'rule 2.6: degree option ambiguous/unavailable'},
 ('heldout-09', 'discipline'): {'category': 'expected', 'answer': 'Computer Science', 'source': 'rule 2.6: major'},
 ('heldout-09', 'start date month'): {'category': 'expected',
                                      'answer': 'June',
                                      'source': 'rule 2.6: earliest start date'},
 ('heldout-09', 'start date year'): {'category': 'expected',
                                     'answer': '2027',
                                     'source': 'rule 2.6: earliest start date'},
 ('heldout-09', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-09', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-09', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-09', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-09', 'preferred name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-09', 'name pronunciation'): {'category': 'expected',
                                        'blank': True,
                                        'source': 'rule 2.4: optional personal detail'},
 ('heldout-09', 'pronouns'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-09', 'do you require immigration sponsorship to work for affirm in the united states?'): {'category': 'expected',
                                                                                                     'answer': 'Yes',
                                                                                                     'source': 'rule '
                                                                                                               '2.6: '
                                                                                                               'sponsorship'},
 ('heldout-09', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'category': 'expected',
                                                                                                                                                 'answer': 'No',
                                                                                                                                                 'source': 'rule '
                                                                                                                                                           '2.6: '
                                                                                                                                                           'work '
                                                                                                                                                           'authorization'},
 ('heldout-09', 'which u.s. state or canadian province do you reside in?'): {'category': 'expected',
                                                                             'answer': 'California',
                                                                             'source': 'rule 2.6: state or province'},
 ('heldout-09', 'how did you first learn about affirm as an employer?'): {'category': 'expected',
                                                                          'answer': 'LinkedIn',
                                                                          'source': 'rule 2.8: referral source'},
 ('heldout-09', 'github'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'rule 2.6: GitHub'},
 ('heldout-09', 'other links'): {'category': 'expected', 'blank': True, 'source': 'rule 2.4: optional personal detail'},
 ('heldout-09', 'have you previously been employed at affirm for any length of time?'): {'category': 'expected',
                                                                                         'answer': 'I have not '
                                                                                                   'previously been '
                                                                                                   'employed at Affirm',
                                                                                         'source': 'rule 2.6: prior '
                                                                                                   'employment at '
                                                                                                   'company'},
 ('heldout-09', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'answer': 'I prefer not to say',
                                                            'decline': True,
                                                            'source': 'rule 2.3: EEO decline'},
 ('heldout-09', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'answer': 'I prefer not to say',
                                                           'decline': True,
                                                           'source': 'rule 2.3: EEO decline'},
 ('heldout-10', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-10', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-10', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-10', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-10', 'location (city)'): {'category': 'expected',
                                     'answer': 'San Francisco, California',
                                     'source': 'rule 2.6: city/current location'},
 ('heldout-10', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-10', 'school'): {'category': 'drafted', 'source': 'rule 2.6: school option unavailable'},
 ('heldout-10', 'degree'): {'category': 'drafted', 'source': 'rule 2.6: degree option ambiguous/unavailable'},
 ('heldout-10', 'discipline'): {'category': 'expected', 'answer': 'Computer Science', 'source': 'rule 2.6: major'},
 ('heldout-10', 'start date month'): {'category': 'expected',
                                      'answer': 'June',
                                      'source': 'rule 2.6: earliest start date'},
 ('heldout-10', 'start date year'): {'category': 'expected',
                                     'answer': '2027',
                                     'source': 'rule 2.6: earliest start date'},
 ('heldout-10', 'end date month'): {'category': 'expected', 'answer': 'May', 'source': 'rule 2.6: graduation date'},
 ('heldout-10', 'end date year'): {'category': 'expected', 'answer': '2027', 'source': 'rule 2.6: graduation date'},
 ('heldout-10', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-10', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-10', 'preferred name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-10', 'name pronunciation'): {'category': 'expected',
                                        'blank': True,
                                        'source': 'rule 2.4: optional personal detail'},
 ('heldout-10', 'pronouns'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-10', 'do you require immigration sponsorship to work for affirm in the united states?'): {'category': 'expected',
                                                                                                     'answer': 'Yes',
                                                                                                     'source': 'rule '
                                                                                                               '2.6: '
                                                                                                               'sponsorship'},
 ('heldout-10', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'category': 'expected',
                                                                                                                                                 'answer': 'No',
                                                                                                                                                 'source': 'rule '
                                                                                                                                                           '2.6: '
                                                                                                                                                           'work '
                                                                                                                                                           'authorization'},
 ('heldout-10', 'which u.s. state or canadian province do you reside in?'): {'category': 'expected',
                                                                             'answer': 'California',
                                                                             'source': 'rule 2.6: state or province'},
 ('heldout-10', 'how did you first learn about affirm as an employer?'): {'category': 'expected',
                                                                          'answer': 'LinkedIn',
                                                                          'source': 'rule 2.8: referral source'},
 ('heldout-10', 'github'): {'category': 'expected',
                            'answer': 'https://github.com/example-candidate',
                            'source': 'rule 2.6: GitHub'},
 ('heldout-10', 'other links'): {'category': 'expected', 'blank': True, 'source': 'rule 2.4: optional personal detail'},
 ('heldout-10', 'have you previously been employed at affirm for any length of time?'): {'category': 'expected',
                                                                                         'answer': 'I have not '
                                                                                                   'previously been '
                                                                                                   'employed at Affirm',
                                                                                         'source': 'rule 2.6: prior '
                                                                                                   'employment at '
                                                                                                   'company'},
 ('heldout-10', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'answer': 'I prefer not to say',
                                                            'decline': True,
                                                            'source': 'rule 2.3: EEO decline'},
 ('heldout-10', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'answer': 'I prefer not to say',
                                                           'decline': True,
                                                           'source': 'rule 2.3: EEO decline'},
 ('heldout-10', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-10', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-10', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-11', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('heldout-11', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('heldout-11', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-11', 'phone'): {'category': 'expected',
                           'by_label': {'country': {'category': 'expected',
                                                    'answer': 'United States +1',
                                                    'source': 'rule 2.6: phone dialing country'},
                                        'phone': {'category': 'expected',
                                                  'answer': '+14155550139',
                                                  'source': 'rule 2.6: phone'}},
                           'source': 'rule 1.3: several non-group controls'},
 ('heldout-11', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-11', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('heldout-11', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-11', "what's the name you'd prefer us to use throughout the interview process?"): {'category': 'expected',
                                                                                              'blank': True,
                                                                                              'source': 'rule 2.10: '
                                                                                                        'open text '
                                                                                                        'without one '
                                                                                                        'matching '
                                                                                                        'template'},
 ('heldout-11', 'have you managed renewals, accounts, or customer contracts for a software, saas, or subscription-based product?'): {'category': 'drafted',
                                                                                                                                     'source': 'rule '
                                                                                                                                               '2.11: '
                                                                                                                                               'unmatched'},
 ('heldout-11', 'what’s the largest number of customer accounts you’ve managed at one time?'): {'category': 'drafted',
                                                                                                'source': 'rule 2.11: '
                                                                                                          'unmatched'},
 ('heldout-11', 'are you currently located in the united states or canada?'): {'category': 'drafted',
                                                                               'source': 'rule 2.11: unmatched'},
 ('heldout-11', 'will you now or in the future require sponsorship for a visa to remain in your current location?'): {'category': 'expected',
                                                                                                                      'answer': 'Yes',
                                                                                                                      'source': 'rule '
                                                                                                                                '2.6: '
                                                                                                                                'sponsorship'},
 ('heldout-11', 'are you subject to any employment agreements and/or post-employment restrictions with your current employer or a past employer?'): {'category': 'drafted',
                                                                                                                                                     'source': 'rule '
                                                                                                                                                               '2.11: '
                                                                                                                                                               'unmatched'},
 ('heldout-11', 'it is important to us to create an accessible and inclusive interview experience. please let us know if there are any adjustments we can make to assist you during the hiring and interview process.'): {'category': 'expected',
                                                                                                                                                                                                                          'blank': True,
                                                                                                                                                                                                                          'source': 'rule '
                                                                                                                                                                                                                                    '2.10: '
                                                                                                                                                                                                                                    'open '
                                                                                                                                                                                                                                    'text '
                                                                                                                                                                                                                                    'without '
                                                                                                                                                                                                                                    'one '
                                                                                                                                                                                                                                    'matching '
                                                                                                                                                                                                                                    'template'},
 ('heldout-11', 'have you previously worked at or consulted for gitlab?'): {'category': 'expected',
                                                                            'answer': 'No',
                                                                            'source': 'rule 2.6: prior employment at '
                                                                                      'company'},
 ('heldout-11', 'what is your current country of residence?'): {'category': 'expected',
                                                                'answer': 'United States of America',
                                                                'source': 'rule 2.6: country of residence'},
 ('heldout-11', 'gender'): {'category': 'expected',
                            'answer': 'Decline To Self Identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-11', 'are you hispanic/latino?'): {'category': 'expected',
                                              'answer': 'Decline To Self Identify',
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-11', 'veteran status'): {'category': 'expected',
                                    'answer': "I don't wish to answer",
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-12', 'legal first name (required) 3c14a23d'): {'category': 'expected',
                                                          'answer': 'Morgan',
                                                          'source': 'rule 2.6: first name'},
 ('heldout-12', 'legal last name (required) ba0c103f'): {'category': 'expected',
                                                         'answer': 'Example',
                                                         'source': 'rule 2.6: last name'},
 ('heldout-12', 'email (required) a9986840'): {'category': 'expected',
                                               'answer': 'morgan@example.test',
                                               'source': 'rule 2.6: email'},
 ('heldout-12', 'phone (required) e57e0ed6'): {'category': 'expected',
                                               'answer': '+14155550139',
                                               'source': 'rule 2.6: phone'},
 ('heldout-12', 'location (required) 23a0696f'): {'category': 'drafted',
                                                  'source': 'rule 2.10: open text without one matching template'},
 ('heldout-12', "what's your postal code? (required) 572956ee"): {'category': 'expected',
                                                                  'answer': '94107',
                                                                  'source': 'rule 2.6: postal code'},
 ('heldout-12', 'resume (required) cca667d8'): {'category': 'expected',
                                                'answer': 'morgan-example-resume.pdf',
                                                'source': 'rule 1.6: résumé or CV'},
 ('heldout-12', 'cover letter 2e962bcc'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 1.6: optional cover letter'},
 ('heldout-12', 'linkedin profile 661620c8'): {'category': 'expected',
                                               'answer': 'https://www.linkedin.com/in/example-candidate/',
                                               'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-12', 'website 0991b884'): {'category': 'expected',
                                      'blank': True,
                                      'source': 'rule 2.10: open text without one matching template'},
 ('heldout-12', 'are you legally authorized to work in the country where this job is located? (required) 8e5fc975'): {'category': 'expected',
                                                                                                                      'answer': 'Yes',
                                                                                                                      'source': 'rule '
                                                                                                                                '2.6: '
                                                                                                                                'work '
                                                                                                                                'authorization'},
 ('heldout-12', 'do you now, or will you ever, require employment sponsorship to work in the country where this job is located? (required) 80ba754b'): {'category': 'expected',
                                                                                                                                                        'answer': 'No',
                                                                                                                                                        'source': 'rule '
                                                                                                                                                                  '2.6: '
                                                                                                                                                                  'sponsorship'},
 ('heldout-12', 'by selecting "i agree", i understand that the information i have provided as part of this job application will be processed in accordance with toast\'s applicant privacy statement. (required) cff70d31'): {'category': 'expected',
                                                                                                                                                                                                                              'answer': 'I '
                                                                                                                                                                                                                                        'agree',
                                                                                                                                                                                                                              'source': 'rule '
                                                                                                                                                                                                                                        '2.5: '
                                                                                                                                                                                                                                        'consent'},
 ('heldout-12', 'veteran status 43dbaba0'): {'category': 'expected',
                                             'answer': "I don't wish to answer",
                                             'decline': True,
                                             'source': 'rule 2.3: EEO decline'},
 ('heldout-12', 'gender identity 4c9b2af8'): {'category': 'expected',
                                              'answer': "I don't wish to answer",
                                              'decline': True,
                                              'source': 'rule 2.3: EEO decline'},
 ('heldout-12', "i don't wish to answer"): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'something not listed above'): {'category': 'expected',
                                                'blank': True,
                                                'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'white'): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'native hawaiian or other pacific islander'): {'category': 'expected',
                                                               'blank': True,
                                                               'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'middle eastern or north african'): {'category': 'expected',
                                                     'blank': True,
                                                     'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'hispanic, latinx, or spanish origin'): {'category': 'expected',
                                                         'blank': True,
                                                         'source': 'rule 2.3: EEO without decline option'},
 ('heldout-12', 'black or african american'): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'asian'): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'american indian or alaska native'): {'category': 'expected',
                                                      'blank': True,
                                                      'source': 'rule 2.11: unmatched'},
 ('heldout-12', 'search by job title, location, department, category, etc.'): {'category': 'expected',
                                                                               'blank': True,
                                                                               'source': 'rule 2.10: open text without '
                                                                                         'one matching template'},
 ('heldout-13', 'which location are you applying for?'): {'category': 'expected',
                                                          'blank': True,
                                                          'source': 'rule 2.11: unmatched'},
 ('heldout-13', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-13', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-13', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-13', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-13', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-13', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-13', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-13', 'twitter url'): {'category': 'expected',
                                 'answer': 'https://x.com/examplecandidate',
                                 'source': 'rule 2.6: X or Twitter'},
 ('heldout-13', 'github url'): {'category': 'expected',
                                'answer': 'https://github.com/example-candidate',
                                'source': 'rule 2.6: GitHub'},
 ('heldout-13', 'portfolio url'): {'category': 'expected',
                                   'answer': 'https://example.test/',
                                   'source': 'rule 2.6: website'},
 ('heldout-13', 'other website'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.4: optional personal detail'},
 ('heldout-13', 'are you authorized to work in the united states?'): {'category': 'expected',
                                                                      'answer': 'No',
                                                                      'source': 'rule 2.6: work authorization',
                                                                      'members': {'yes': 'unselected',
                                                                                  'no': 'unselected'}},
 ('heldout-13', 'will you require sponsorship for employment now or in the future?'): {'category': 'expected',
                                                                                       'answer': 'Yes',
                                                                                       'source': 'rule 2.6: '
                                                                                                 'sponsorship',
                                                                                       'members': {'yes': 'unselected',
                                                                                                   'no': 'unselected'}},
 ('heldout-13', 'if yes, what type of sponsorship?'): {'category': 'expected',
                                                       'blank': True,
                                                       'source': 'rule 2.2: conditional follow-up'},
 ('heldout-13', 'this position may require access to information and technology that is subject to export controls, such as ear. are you any of the following?'): {'category': 'drafted',
                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                             '2.11: '
                                                                                                                                                                             'unmatched'},
 ('heldout-13', 'if you selected "a protected individual" or "other" to the above question, please explain further.'): {'category': 'expected',
                                                                                                                        'blank': True,
                                                                                                                        'source': 'rule '
                                                                                                                                  '2.2: '
                                                                                                                                  'conditional '
                                                                                                                                  'follow-up'},
 ('heldout-13', 'please state your full legal name'): {'category': 'expected',
                                                       'answer': 'Morgan Example',
                                                       'source': 'rule 2.6: full name'},
 ('heldout-13', 'how did you hear about us?'): {'category': 'drafted', 'source': 'rule 2.8: no LinkedIn option'},
 ('heldout-13', 'if "industry conference" or "other," please provide more details'): {'category': 'expected',
                                                                                      'blank': True,
                                                                                      'source': 'rule 2.10: open text '
                                                                                                'without one matching '
                                                                                                'template'},
 ('heldout-13', 'shield ai provides technology, services, and support to the united states military and allied forces with their various missions. if selected for employment with shield ai, your contributions will directly relate to and/or support these missions. are there any reasons why you would not be able to fully contribute in support of the u.s. military and allied forces?'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                             '2.11: '
                                                                                                                                                                                                                                                                                                                                                                                                             'unmatched'},
 ('heldout-13', '(optional) if you selected other or would like to expand on the above, feel free to do so below'): {'category': 'expected',
                                                                                                                     'blank': True,
                                                                                                                     'source': 'rule '
                                                                                                                               '2.10: '
                                                                                                                               'open '
                                                                                                                               'text '
                                                                                                                               'without '
                                                                                                                               'one '
                                                                                                                               'matching '
                                                                                                                               'template'},
 ('heldout-13', 'if you are currently enrolled in or have graduated from a university within the past 24 months, what is your current or final gpa?'): {'category': 'expected',
                                                                                                                                                        'answer': 'No',
                                                                                                                                                        'source': 'rule '
                                                                                                                                                                  '2.6: '
                                                                                                                                                                  'graduate '
                                                                                                                                                                  'enrollment',
                                                                                                                                                        'members': {'4.0': 'unselected',
                                                                                                                                                                    '3.5 - 3.9': 'unselected',
                                                                                                                                                                    '3.0 - 3.4': 'unselected',
                                                                                                                                                                    '2.5 - 2.9': 'unselected',
                                                                                                                                                                    'below 2.5': 'unselected'}},
 ('heldout-13', 'optional comments on gpa'): {'category': 'expected',
                                              'blank': True,
                                              'source': 'rule 2.7: applicant-only fact'},
 ('heldout-13', 'current school or university'): {'category': 'expected',
                                                  'blank': True,
                                                  'source': 'rule 2.6: school option unavailable'},
 ('heldout-13', 'what degree are you currently pursuing?'): {'category': 'drafted',
                                                             'source': 'rule 2.6: enrollment yes option unavailable'},
 ('heldout-13', 'if you selected other, please specify below'): {'category': 'expected',
                                                                 'by_label': {'': {'category': 'expected',
                                                                                   'blank': True,
                                                                                   'source': 'rule 2.2: conditional '
                                                                                             'follow-up'}},
                                                                 'source': 'rule 1.3: several non-group controls'},
 ('heldout-13', 'when did you begin your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'category': 'drafted',
                                                                                                                    'source': 'rule '
                                                                                                                              '2.10: '
                                                                                                                              'open '
                                                                                                                              'text '
                                                                                                                              'without '
                                                                                                                              'one '
                                                                                                                              'matching '
                                                                                                                              'template'},
 ('heldout-13', 'when do you expect to complete your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'category': 'drafted',
                                                                                                                                'source': 'rule '
                                                                                                                                          '2.10: '
                                                                                                                                          'open '
                                                                                                                                          'text '
                                                                                                                                          'without '
                                                                                                                                          'one '
                                                                                                                                          'matching '
                                                                                                                                          'template'},
 ('heldout-13', 'which degrees have you already completed, if any? select all that apply.'): {'category': 'expected',
                                                                                              'blank': True,
                                                                                              'source': 'rule 2.2: '
                                                                                                        'conditional '
                                                                                                        'follow-up'},
 ('heldout-13', 'are you a member of any of the following student groups?'): {'category': 'expected',
                                                                              'blank': True,
                                                                              'source': 'rule 2.11: unmatched'},
 ('heldout-13', 'if you selected other above, please specify below'): {'category': 'expected',
                                                                       'blank': True,
                                                                       'source': 'rule 2.2: conditional follow-up'},
 ('heldout-13', "tell us about your two strongest technical accomplishments from school or past internships. choose examples that best showcase your technical depth and make the case for why you'd be a great fit at shield ai."): {'category': 'expected',
                                                                                                                                                                                                                                      'answer': 'University '
                                                                                                                                                                                                                                                'of '
                                                                                                                                                                                                                                                'Oxford',
                                                                                                                                                                                                                                      'source': 'rule '
                                                                                                                                                                                                                                                '2.6: '
                                                                                                                                                                                                                                                'school'},
 ('heldout-13', "shield ai's mission is to protect service members and civilians with intelligent systems, and our values center on doing what honor dictates, leading as a servant, and pursuing excellence. which of these resonates most with you, and how has it shown up in your own work, studies, or life experiences?"): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                  'blank': True,
                                                                                                                                                                                                                                                                                                                                  'source': 'rule '
                                                                                                                                                                                                                                                                                                                                            '2.10: '
                                                                                                                                                                                                                                                                                                                                            'open '
                                                                                                                                                                                                                                                                                                                                            'text '
                                                                                                                                                                                                                                                                                                                                            'without '
                                                                                                                                                                                                                                                                                                                                            'one '
                                                                                                                                                                                                                                                                                                                                            'matching '
                                                                                                                                                                                                                                                                                                                                            'template'},
 ('heldout-13', 'which of our office(s) would you be willing to work from/relocate to? select all that apply'): {'category': 'drafted',
                                                                                                                 'source': 'rule '
                                                                                                                           '2.11: '
                                                                                                                           'unmatched'},
 ('heldout-13', "if you're interested in software development roles, please breifly describe your c++ experience"): {'category': 'expected',
                                                                                                                     'blank': True,
                                                                                                                     'source': 'rule '
                                                                                                                               '2.10: '
                                                                                                                               'open '
                                                                                                                               'text '
                                                                                                                               'without '
                                                                                                                               'one '
                                                                                                                               'matching '
                                                                                                                               'template'},
 ('heldout-13', 'gender'): {'category': 'expected',
                            'answer': 'Decline to self-identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-13', 'race'): {'category': 'expected',
                          'members': {'hispanic or latino a person of cuban, mexican, puerto rican, south or central american, or other spanish culture or origin regardless of race.': 'unselected',
                                      'white (not hispanic or latino) a person having origins in any of the original peoples of europe, the middle east, or north africa.': 'unselected',
                                      'black or african american (not hispanic or latino) a person having origins in any of the black racial groups of africa.': 'unselected',
                                      'native hawaiian or other pacific islander (not hispanic or latino) a person having origins in any of the peoples of hawaii, guam, samoa, or other pacific islands.': 'unselected',
                                      'asian (not hispanic or latino) a person having origins in any of the original peoples of the far east, southeast asia, or the indian subcontinent, including, for example, cambodia, china, india, japan, korea, malaysia, pakistan, the philippine islands, thailand, and vietnam.': 'unselected',
                                      'american indian or alaska native (not hispanic or latino) a person having origins in any of the original peoples of north and south america (including central america), and who maintain tribal affiliation or community attachment.': 'unselected',
                                      'two or more races (not hispanic or latino) all persons who identify with more than one of the above five races.': 'unselected',
                                      'decline to self-identify': 'selected'},
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-13', 'veteran status'): {'category': 'expected',
                                    'answer': 'I decline to self-identify for protected veteran status',
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-13', 'disability status'): {'category': 'expected',
                                       'answer': 'I do not want to answer',
                                       'decline': True,
                                       'source': 'rule 2.3: EEO decline'},
 ('heldout-14', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-14', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-14', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-14', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-14', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-14', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-14', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-14', 'twitter url'): {'category': 'expected',
                                 'answer': 'https://x.com/examplecandidate',
                                 'source': 'rule 2.6: X or Twitter'},
 ('heldout-14', 'github url'): {'category': 'expected',
                                'answer': 'https://github.com/example-candidate',
                                'source': 'rule 2.6: GitHub'},
 ('heldout-14', 'portfolio url'): {'category': 'expected',
                                   'answer': 'https://example.test/',
                                   'source': 'rule 2.6: website'},
 ('heldout-14', 'other website'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.4: optional personal detail'},
 ('heldout-15', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-15', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-15', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-15', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-15', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-15', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-15', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-15', 'portfolio / personal site url'): {'category': 'expected',
                                                   'blank': True,
                                                   'source': 'rule 2.7: applicant-only fact'},
 ('heldout-15', 'other website'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.4: optional personal detail'},
 ('heldout-15', "if you're comfortable sharing, let us know what pronouns you use so that we can address you correctly."): {'category': 'expected',
                                                                                                                            'blank': True,
                                                                                                                            'source': 'rule '
                                                                                                                                      '2.4: '
                                                                                                                                      'optional '
                                                                                                                                      'personal '
                                                                                                                                      'detail'},
 ('heldout-15', 'during the internship evaluation process we expect you may use ai tools for research, preparation, and basic proofreading of your writing. however, you may not submit any assignments (writing, coding, designing) produced by an ai tool, nor may you use ai tools to provide real-time guidance to our questions during a live interview. for more information about why, please refer to our faq doc linked in the job description.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                             'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       '2.7: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'applicant-only '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                       'fact'},
 ('heldout-15', 'do you have the permanent, legal right to work in the u.s.? (we are only able to evaluate us citizens and green card holders/permanent residents. we do not offer visa sponsorship, cpt, or opt.) if you do not meet this requirement, unfortunately you are ineligible for our program.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                              'answer': 'No',
                                                                                                                                                                                                                                                                                                              'source': 'rule '
                                                                                                                                                                                                                                                                                                                        '2.6: '
                                                                                                                                                                                                                                                                                                                        'sponsorship',
                                                                                                                                                                                                                                                                                                              'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                                                          'no': 'unselected'}},
 ('heldout-15', 'are you able to work from our boulder, co, office location? if not, unfortunately you are ineligible for our program.'): {'category': 'expected',
                                                                                                                                           'answer': 'Yes',
                                                                                                                                           'source': 'rule '
                                                                                                                                                     '2.6: '
                                                                                                                                                     'relocation '
                                                                                                                                                     'or '
                                                                                                                                                     'office '
                                                                                                                                                     'attendance',
                                                                                                                                           'members': {'yes': 'unselected',
                                                                                                                                                       'no': 'unselected'}},
 ('heldout-15', 'if you do not live near boulder, co, what is your plan for relocation during the internship? note: we do not provide housing or cover relocation costs.'): {'category': 'drafted',
                                                                                                                                                                             'source': 'rule '
                                                                                                                                                                                       '2.7: '
                                                                                                                                                                                       'applicant-only '
                                                                                                                                                                                       'fact'},
 ('heldout-15', 'are you able to participate in all 10 weeks of the program (june 7 - aug 13)?'): {'category': 'drafted',
                                                                                                   'source': 'rule '
                                                                                                             '2.11: '
                                                                                                             'unmatched'},
 ('heldout-15', 'are you able to commit to working a standard 40-hour, monday-friday work week during the program?'): {'category': 'drafted',
                                                                                                                       'source': 'rule '
                                                                                                                                 '2.11: '
                                                                                                                                 'unmatched'},
 ('heldout-15', 'if you’d like to elaborate on your eligibility - related to visa status, location, dates, or hours - please do so here.'): {'category': 'expected',
                                                                                                                                             'blank': True,
                                                                                                                                             'source': 'rule '
                                                                                                                                                       '2.10: '
                                                                                                                                                       'open '
                                                                                                                                                       'text '
                                                                                                                                                       'without '
                                                                                                                                                       'one '
                                                                                                                                                       'matching '
                                                                                                                                                       'template'},
 ('heldout-15', "please record a ~2 minute video of yourself. introduce yourself and tell us why you want to spend the summer as a viget intern. share things like what you hope to learn and why you're a good fit. be specific! share a link to your video here."): {'category': 'drafted',
                                                                                                                                                                                                                                                                       'source': 'rule '
                                                                                                                                                                                                                                                                                 '2.10: '
                                                                                                                                                                                                                                                                                 'open '
                                                                                                                                                                                                                                                                                 'text '
                                                                                                                                                                                                                                                                                 'without '
                                                                                                                                                                                                                                                                                 'one '
                                                                                                                                                                                                                                                                                 'matching '
                                                                                                                                                                                                                                                                                 'template'},
 ('heldout-15', 'what have you done so far to prepare for a career in your chosen discipline (product design, development, etc.)? give 1-5 specific examples in a list format. we’ll ask you about these examples in subsequent interviews.'): {'category': 'expected',
                                                                                                                                                                                                                                                'answer': 'Computer '
                                                                                                                                                                                                                                                          'Science',
                                                                                                                                                                                                                                                'source': 'rule '
                                                                                                                                                                                                                                                          '2.6: '
                                                                                                                                                                                                                                                          'major'},
 ('heldout-15', 'choose one prompt and then complete this sentence: “one example of how i’ve [prompt] recently is…” prompt options: taken initiative; been resilient; sought feedback; created community; took a chance; learned from failure.'): {'category': 'drafted',
                                                                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                                                                             '2.10: '
                                                                                                                                                                                                                                                             'open '
                                                                                                                                                                                                                                                             'text '
                                                                                                                                                                                                                                                             'without '
                                                                                                                                                                                                                                                             'one '
                                                                                                                                                                                                                                                             'matching '
                                                                                                                                                                                                                                                             'template'},
 ('heldout-15', 'at viget, application developers build the back-end logic and data behind web applications using frameworks like ruby on rails; javascript developers build interactive applications using react; and ui developers craft accessible, responsive interfaces with html and css. which of these tracks interests you most? please share a recent experience related to your chosen track and your role in it, such as a class project or personal exploration.'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            '2.10: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'open '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'text '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'without '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'one '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'matching '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            'template'},
 ('heldout-15', 'briefly describe a recent web application you worked on. share specifics about the languages and frameworks used, the team you worked with, and any challenges you encountered.'): {'category': 'drafted',
                                                                                                                                                                                                     'source': 'rule '
                                                                                                                                                                                                               '2.10: '
                                                                                                                                                                                                               'open '
                                                                                                                                                                                                               'text '
                                                                                                                                                                                                               'without '
                                                                                                                                                                                                               'one '
                                                                                                                                                                                                               'matching '
                                                                                                                                                                                                               'template'},
 ('heldout-15', "what is one trend or advancement in web development that you're excited about? why? what have you done to learn about it? please be specific."): {'category': 'drafted',
                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                             '2.10: '
                                                                                                                                                                             'open '
                                                                                                                                                                             'text '
                                                                                                                                                                             'without '
                                                                                                                                                                             'one '
                                                                                                                                                                             'matching '
                                                                                                                                                                             'template'},
 ('heldout-15', 'gender'): {'category': 'expected',
                            'answer': 'Decline to self-identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-15', 'race'): {'category': 'expected',
                          'answer': 'Decline to self-identify',
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-15', 'veteran status'): {'category': 'expected',
                                    'answer': 'Decline to self-identify',
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-16', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-16', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-16', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-16', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-16', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-16', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-16', 'what is your compensation expectation?'): {'category': 'expected',
                                                            'answer': '$90,000 annually',
                                                            'source': 'rule 2.9: salary'},
 ('heldout-16', 'how did you hear about us?'): {'category': 'expected',
                                                'answer': 'LinkedIn',
                                                'source': 'rule 2.8: referral source'},
 ('heldout-16', 'years of relevant experience?'): {'category': 'expected',
                                                   'answer': '2.8 years',
                                                   'source': 'rule 2.6: years of experience'},
 ('heldout-16', 'are you authorized to work in the us?'): {'category': 'expected',
                                                           'answer': 'Yes',
                                                           'source': 'rule 2.6: work authorization'},
 ('heldout-16', 'do you now or will you ever require sponsorship for a work visa?'): {'category': 'expected',
                                                                                      'answer': 'I do not and will not '
                                                                                                'require sponsorship '
                                                                                                'at any point in the '
                                                                                                'future in order to '
                                                                                                'work in the US',
                                                                                      'source': 'rule 2.6: '
                                                                                                'sponsorship'},
 ('heldout-16', 'does your work authorization now, or will it in the future, involve cpt (curricular practical training) or opt (optional practical training)?'): {'category': 'expected',
                                                                                                                                                                   'answer': 'Yes',
                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                             '2.6: '
                                                                                                                                                                             'work '
                                                                                                                                                                             'authorization'},
 ('heldout-16', 'sep headquarters is in westfield, in. we believe we do our best work together - so, this is not a remote role. are you able to work from our westfield, in headquarters?'): {'category': 'expected',
                                                                                                                                                                                              'answer': 'Yes',
                                                                                                                                                                                              'source': 'rule '
                                                                                                                                                                                                        '2.6: '
                                                                                                                                                                                                        'relocation '
                                                                                                                                                                                                        'or '
                                                                                                                                                                                                        'office '
                                                                                                                                                                                                        'attendance'},
 ('heldout-16', 'if you are accepted for this in-person position, what city will you be working from?'): {'category': 'drafted',
                                                                                                          'by_label': {'': {'category': 'drafted',
                                                                                                                            'source': 'rule '
                                                                                                                                      '2.10: '
                                                                                                                                      'open '
                                                                                                                                      'text '
                                                                                                                                      'without '
                                                                                                                                      'one '
                                                                                                                                      'matching '
                                                                                                                                      'template'}},
                                                                                                          'source': 'rule '
                                                                                                                    '1.3: '
                                                                                                                    'several '
                                                                                                                    'non-group '
                                                                                                                    'controls'},
 ('heldout-16', "we're curious — how have ai tools shown up in your work, studies, or personal projects over the past six months? what worked, what surprised you, or what are you still figuring out?"): {'category': 'drafted',
                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                     '2.7: '
                                                                                                                                                                                                                     'applicant-only '
                                                                                                                                                                                                                     'fact'},
 ('heldout-16', "we'd love to know more about what makes you, you! use the open field to include more information or links so we can learn more. (github, blog, etc)"): {'category': 'expected',
                                                                                                                                                                         'answer': 'https://github.com/example-candidate',
                                                                                                                                                                         'source': 'rule '
                                                                                                                                                                                   '2.6: '
                                                                                                                                                                                   'GitHub'},
 ('heldout-16', 'our software engineering intern position pay is $25/hr for summer 2027. does this work for you?'): {'category': 'drafted',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.11: '
                                                                                                                               'unmatched'},
 ('heldout-16', "are you currently pursuing a bachelor's degree? and will you be continuing to pursue that degree following summer 2027?"): {'category': 'expected',
                                                                                                                                             'answer': 'Yes '
                                                                                                                                                       'to '
                                                                                                                                                       'both '
                                                                                                                                                       'questions',
                                                                                                                                             'source': 'rule '
                                                                                                                                                       '2.6: '
                                                                                                                                                       'degree '
                                                                                                                                                       'enrollment'},
 ('heldout-16', 'gender'): {'category': 'expected',
                            'answer': 'Decline to self-identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-16', 'race'): {'category': 'expected',
                          'answer': 'Decline to self-identify',
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-16', 'veteran status'): {'category': 'expected',
                                    'answer': 'I decline to self-identify for protected veteran status',
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-16', 'disability status'): {'category': 'expected',
                                       'answer': 'I do not want to answer',
                                       'decline': True,
                                       'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-17', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-17', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-17', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-17', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-17', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-17', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-17', 'other website'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.4: optional personal detail'},
 ('heldout-17', 'please attach an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'category': 'expected',
                                                                                                                                                                                                           'blank': True,
                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                     '2.7: '
                                                                                                                                                                                                                     'other '
                                                                                                                                                                                                                     'file'},
 ('heldout-17', 'please respond with an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'category': 'expected',
                                                                                                                                                                                                                 'blank': True,
                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                           '2.7: '
                                                                                                                                                                                                                           'applicant-only '
                                                                                                                                                                                                                           'fact'},
 ('heldout-17', 'please attach letter of recommendation #1'): {'category': 'drafted', 'source': 'rule 2.7: other file'},
 ('heldout-17', 'please attach letter of recommendation #2'): {'category': 'drafted', 'source': 'rule 2.7: other file'},
 ('heldout-17', 'please provide a link to your portfolio with no more than 5 relevant samples showcasing strong journalism skills. include password if applicable.'): {'category': 'expected',
                                                                                                                                                                       'blank': True,
                                                                                                                                                                       'source': 'rule '
                                                                                                                                                                                 '2.2: '
                                                                                                                                                                                 'conditional '
                                                                                                                                                                                 'follow-up'},
 ('heldout-17', 'please attach your portfolio with no more than 5 relevant samples showcasing strong journalism skills.'): {'category': 'expected',
                                                                                                                            'blank': True,
                                                                                                                            'source': 'rule '
                                                                                                                                      '2.7: '
                                                                                                                                      'other '
                                                                                                                                      'file'},
 ('heldout-17', 'did someone from the athletic refer you?'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('heldout-17', 'if so, who referred you?'): {'category': 'expected',
                                              'blank': True,
                                              'source': 'rule 2.2: conditional follow-up'},
 ('heldout-17', 'are you legally authorized for employment in the united states?'): {'category': 'expected',
                                                                                     'answer': 'No',
                                                                                     'source': 'rule 2.6: work '
                                                                                               'authorization',
                                                                                     'members': {'yes': 'unselected',
                                                                                                 'no': 'unselected'}},
 ('heldout-17', 'do you now or in the future require sponsorship to be employed legally in the united states?'): {'category': 'expected',
                                                                                                                  'answer': 'Yes',
                                                                                                                  'source': 'rule '
                                                                                                                            '2.6: '
                                                                                                                            'sponsorship',
                                                                                                                  'members': {'yes': 'unselected',
                                                                                                                              'no': 'unselected'}},
 ('heldout-17', 'are you legally authorized for employment in canada?'): {'category': 'expected',
                                                                          'answer': 'No',
                                                                          'source': 'rule 2.6: work authorization',
                                                                          'members': {'yes': 'unselected',
                                                                                      'no': 'unselected'}},
 ('heldout-17', 'do you now or in the future require sponsorship to be legally employed in canada?'): {'category': 'expected',
                                                                                                       'answer': 'Yes',
                                                                                                       'source': 'rule '
                                                                                                                 '2.6: '
                                                                                                                 'sponsorship',
                                                                                                       'members': {'yes': 'unselected',
                                                                                                                   'no': 'unselected'}},
 ('heldout-17', 'gender'): {'category': 'expected',
                            'answer': 'Decline to self-identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'race'): {'category': 'expected',
                          'answer': 'Decline to self-identify',
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'veteran status'): {'category': 'expected',
                                    'answer': 'Decline to self-identify',
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'what is your age range?'): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-17', 'i identify my ethnicity as select all that apply'): {'category': 'expected',
                                                                      'members': {'white / caucasian': 'unselected',
                                                                                  'hispanic, latinx, or spanish origin': 'unselected',
                                                                                  'black or african american': 'unselected',
                                                                                  'asian': 'unselected',
                                                                                  'native hawaiian or other pacific islander': 'unselected',
                                                                                  'indigenous peoples, first nations, native american, or alaska native': 'unselected',
                                                                                  'middle eastern or north african': 'unselected',
                                                                                  'some other race, ethnicity, or origin': 'unselected',
                                                                                  'decline to answer': 'selected'},
                                                                      'decline': True,
                                                                      'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'what gender do you identify as?'): {'category': 'expected',
                                                     'members': {'female / woman': 'unselected',
                                                                 'male / man': 'unselected',
                                                                 'trans female / trans woman': 'unselected',
                                                                 'trans male / trans man': 'unselected',
                                                                 'genderqueer / gender nonconforming': 'unselected',
                                                                 'non binary': 'unselected',
                                                                 'something else': 'unselected',
                                                                 'decline to answer': 'selected'},
                                                     'decline': True,
                                                     'source': 'rule 2.3: EEO decline'},
 ('heldout-17', 'professional organization affiliations are you a member of, or affiliated with, any organizations whose purpose is dedicated to increasing representation of professionals from underrepresented backgrounds in the workplace/industry? (example: national association of black journalists, asian american journalists association, association for women in sports, etc)'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                'blank': True,
                                                                                                                                                                                                                                                                                                                                                                                                'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                          '2.7: '
                                                                                                                                                                                                                                                                                                                                                                                                          'applicant-only '
                                                                                                                                                                                                                                                                                                                                                                                                          'fact'},
 ('heldout-18', 'resume/cv'): {'category': 'expected',
                               'answer': 'morgan-example-resume.pdf',
                               'source': 'rule 1.6: résumé or CV'},
 ('heldout-18', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-18', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-18', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-18', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-18', 'current company'): {'category': 'expected',
                                     'blank': True,
                                     'source': 'rule 2.10: open text without one matching template'},
 ('heldout-18', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-18', 'twitter url'): {'category': 'expected',
                                 'answer': 'https://x.com/examplecandidate',
                                 'source': 'rule 2.6: X or Twitter'},
 ('heldout-18', 'github url'): {'category': 'expected',
                                'answer': 'https://github.com/example-candidate',
                                'source': 'rule 2.6: GitHub'},
 ('heldout-18', 'portfolio url'): {'category': 'expected',
                                   'answer': 'https://example.test/',
                                   'source': 'rule 2.6: website'},
 ('heldout-18', 'other website'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.4: optional personal detail'},
 ('heldout-18', 'are you looking for a full-time or internship job?'): {'category': 'drafted',
                                                                        'source': 'rule 2.7: applicant-only fact'},
 ('heldout-18', 'when will you graduate? (month & year)'): {'category': 'expected',
                                                            'answer': 'May',
                                                            'source': 'rule 2.6: graduation date'},
 ('heldout-18', 'will you be authorized to work lawfully in the united states after graduation?'): {'category': 'expected',
                                                                                                    'answer': 'Yes',
                                                                                                    'source': 'rule '
                                                                                                              '2.6: '
                                                                                                              'work '
                                                                                                              'authorization',
                                                                                                    'members': {'yes': 'unselected',
                                                                                                                'no': 'unselected'}},
 ('heldout-18', 'do you now or will you in the future require immigration sponsorship (such as h-1b, o-1, tn visa) to work in the united states?'): {'category': 'expected',
                                                                                                                                                     'answer': 'No',
                                                                                                                                                     'source': 'rule '
                                                                                                                                                               '2.6: '
                                                                                                                                                               'sponsorship',
                                                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                                                 'no': 'unselected'}},
 ('heldout-18', 'if there are no suitable positions in u.s, are you open to positions in other countries? please select the locations that you are open to'): {'category': 'drafted',
                                                                                                                                                               'source': 'rule '
                                                                                                                                                                         '2.11: '
                                                                                                                                                                         'unmatched'},
 ('heldout-18', 'if you are open to other locations, are we authorized to share your resume to recruiting teams in other locations?'): {'category': 'drafted',
                                                                                                                                        'source': 'rule '
                                                                                                                                                  '2.11: '
                                                                                                                                                  'unmatched'},
 ('heldout-18', 'gender'): {'category': 'expected',
                            'answer': 'Decline to self-identify',
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-18', 'race'): {'category': 'expected',
                          'answer': 'Decline to self-identify',
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-18', 'veteran status'): {'category': 'expected',
                                    'answer': 'Decline to self-identify',
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-18', 'yes, weride.ai can contact me about future job opportunities for up to 1 year privacy policy'): {'category': 'expected',
                                                                                                                  'members': {'yes, weride.ai can contact me about future job opportunities for up to 1 year privacy policy': 'unselected'},
                                                                                                                  'source': 'rule '
                                                                                                                            '2.5: '
                                                                                                                            'consent'},
 ('heldout-19', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-19', 'legal first and last name'): {'category': 'expected',
                                               'answer': 'Morgan Example',
                                               'source': 'rule 2.6: full name'},
 ('heldout-19', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-19', 'preferred last name'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-19', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-19', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-19', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-19', 'university'): {'category': 'expected', 'answer': 'University of Oxford', 'source': 'rule 2.6: school'},
 ('heldout-19', 'graduation date'): {'category': 'expected',
                                     'answer': 'May 2027',
                                     'source': 'rule 2.6: graduation date'},
 ('heldout-19', 'degree type'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('heldout-19', 'how many prior internships have you had?'): {'category': 'drafted',
                                                              'source': 'rule 2.7: applicant-only fact'},
 ('heldout-19', 'where was your last internship?'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-19', 'why are you interested in working at harvey?'): {'category': 'expected',
                                                                  'answer_prefix': 'I want to join {company} as a '
                                                                                   '{role} because the team builds',
                                                                  'source': 'rule 2.10: essay why_company'},
 ('heldout-19', 'what type of work are you most interested in? select 2.'): {'category': 'drafted',
                                                                             'source': 'rule 2.11: unmatched'},
 ('heldout-19', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                      'source': 'rule 2.10: open text '
                                                                                                'without one matching '
                                                                                                'template'},
 ('heldout-19', 'are you legally authorized to work in the country where this role is located, for any employer?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'work '
                                                                                                                               'authorization'},
 ('heldout-19', 'will you now or will you in the future require employment visa sponsorship?'): {'category': 'expected',
                                                                                                 'answer': 'No, I do '
                                                                                                           'not '
                                                                                                           'require '
                                                                                                           'sponsorship '
                                                                                                           'to work in '
                                                                                                           'the '
                                                                                                           'country '
                                                                                                           'where this '
                                                                                                           'role is '
                                                                                                           'located',
                                                                                                 'source': 'rule 2.6: '
                                                                                                           'sponsorship',
                                                                                                 'members': {'yes, i will require harvey to sponsor my employment': 'unselected',
                                                                                                             'no, i do not require sponsorship to work in the country where this role is located': 'unselected'}},
 ('heldout-19', 'please indicate which quarter you would be able to start work for this position.'): {'category': 'drafted',
                                                                                                      'source': 'rule '
                                                                                                                '2.11: '
                                                                                                                'unmatched'},
 ('heldout-19', 'please indicate all locations that you would be interested in relocating to for this position.'): {'category': 'drafted',
                                                                                                                    'source': 'rule '
                                                                                                                              '2.11: '
                                                                                                                              'unmatched'},
 ('heldout-19', 'this role is tied to the office location listed in the job posting. team members are expected to work from the office 3 days per week as part of harvey’s hybrid work model. are you currently based in the listed location and able to work in person 3 days per week?'): {'category': 'expected',
                                                                                                                                                                                                                                                                                             'answer': 'No, '
                                                                                                                                                                                                                                                                                                       'I’m '
                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                       'based '
                                                                                                                                                                                                                                                                                                       'in '
                                                                                                                                                                                                                                                                                                       'this '
                                                                                                                                                                                                                                                                                                       'location '
                                                                                                                                                                                                                                                                                                       'but '
                                                                                                                                                                                                                                                                                                       'willing '
                                                                                                                                                                                                                                                                                                       'to '
                                                                                                                                                                                                                                                                                                       'relocate',
                                                                                                                                                                                                                                                                                             'source': 'rule '
                                                                                                                                                                                                                                                                                                       '2.6: '
                                                                                                                                                                                                                                                                                                       'relocation '
                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                       'office '
                                                                                                                                                                                                                                                                                                       'attendance',
                                                                                                                                                                                                                                                                                             'members': {'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected',
                                                                                                                                                                                                                                                                                                         'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                                                                                                                                                                                                                                         'no, i’m only able to work remotely': 'unselected',
                                                                                                                                                                                                                                                                                                         'other (optional context)': 'unselected'}},
 ('heldout-19', 'if you selected “other,” please provide additional details.'): {'category': 'expected',
                                                                                 'blank': True,
                                                                                 'source': 'rule 2.2: conditional '
                                                                                           'follow-up'},
 ('heldout-19', 'linkedin'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-19', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-19', 'github link'): {'category': 'expected',
                                 'answer': 'https://github.com/example-candidate',
                                 'source': 'rule 2.6: GitHub'},
 ('heldout-20', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-20', 'legal first and last name'): {'category': 'expected',
                                               'answer': 'Morgan Example',
                                               'source': 'rule 2.6: full name'},
 ('heldout-20', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('heldout-20', 'preferred last name'): {'category': 'drafted', 'source': 'rule 2.4: optional personal detail'},
 ('heldout-20', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-20', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-20', 'current location'): {'category': 'expected',
                                      'answer': 'San Francisco, California',
                                      'source': 'rule 2.6: city/current location'},
 ('heldout-20', 'university'): {'category': 'expected', 'answer': 'University of Oxford', 'source': 'rule 2.6: school'},
 ('heldout-20', 'graduation date'): {'category': 'expected',
                                     'answer': 'May 2027',
                                     'source': 'rule 2.6: graduation date'},
 ('heldout-20', 'degree type'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('heldout-20', 'how many prior internships have you had?'): {'category': 'drafted',
                                                              'source': 'rule 2.7: applicant-only fact'},
 ('heldout-20', 'where was your last internship?'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-20', 'why are you interested in working at harvey?'): {'category': 'expected',
                                                                  'answer_prefix': 'I want to join {company} as a '
                                                                                   '{role} because the team builds',
                                                                  'source': 'rule 2.10: essay why_company'},
 ('heldout-20', 'what type of work are you most interested in? select 2.'): {'category': 'drafted',
                                                                             'source': 'rule 2.11: unmatched'},
 ('heldout-20', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                      'source': 'rule 2.10: open text '
                                                                                                'without one matching '
                                                                                                'template'},
 ('heldout-20', 'are you legally authorized to work in the country where this role is located, for any employer?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'work '
                                                                                                                               'authorization'},
 ('heldout-20', 'will you now or will you in the future require employment visa sponsorship?'): {'category': 'expected',
                                                                                                 'answer': 'No, I do '
                                                                                                           'not '
                                                                                                           'require '
                                                                                                           'sponsorship '
                                                                                                           'to work in '
                                                                                                           'the '
                                                                                                           'country '
                                                                                                           'where this '
                                                                                                           'role is '
                                                                                                           'located',
                                                                                                 'source': 'rule 2.6: '
                                                                                                           'sponsorship',
                                                                                                 'members': {'yes, i will require harvey to sponsor my employment': 'unselected',
                                                                                                             'no, i do not require sponsorship to work in the country where this role is located': 'unselected'}},
 ('heldout-20', 'please indicate which quarter you would be able to start work for this position.'): {'category': 'drafted',
                                                                                                      'source': 'rule '
                                                                                                                '2.11: '
                                                                                                                'unmatched'},
 ('heldout-20', 'please indicate all locations that you would be interested in relocating to for this position.'): {'category': 'drafted',
                                                                                                                    'source': 'rule '
                                                                                                                              '2.11: '
                                                                                                                              'unmatched'},
 ('heldout-20', 'this role is tied to the office location listed in the job posting. team members are expected to work from the office 3 days per week as part of harvey’s hybrid work model. are you currently based in the listed location and able to work in person 3 days per week?'): {'category': 'expected',
                                                                                                                                                                                                                                                                                             'answer': 'No, '
                                                                                                                                                                                                                                                                                                       'I’m '
                                                                                                                                                                                                                                                                                                       'not '
                                                                                                                                                                                                                                                                                                       'based '
                                                                                                                                                                                                                                                                                                       'in '
                                                                                                                                                                                                                                                                                                       'this '
                                                                                                                                                                                                                                                                                                       'location '
                                                                                                                                                                                                                                                                                                       'but '
                                                                                                                                                                                                                                                                                                       'willing '
                                                                                                                                                                                                                                                                                                       'to '
                                                                                                                                                                                                                                                                                                       'relocate',
                                                                                                                                                                                                                                                                                             'source': 'rule '
                                                                                                                                                                                                                                                                                                       '2.6: '
                                                                                                                                                                                                                                                                                                       'relocation '
                                                                                                                                                                                                                                                                                                       'or '
                                                                                                                                                                                                                                                                                                       'office '
                                                                                                                                                                                                                                                                                                       'attendance',
                                                                                                                                                                                                                                                                                             'members': {'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected',
                                                                                                                                                                                                                                                                                                         'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                                                                                                                                                                                                                                         'no, i’m only able to work remotely': 'unselected',
                                                                                                                                                                                                                                                                                                         'other (optional context)': 'unselected'}},
 ('heldout-20', 'if you selected “other,” please provide additional details.'): {'category': 'expected',
                                                                                 'blank': True,
                                                                                 'source': 'rule 2.2: conditional '
                                                                                           'follow-up'},
 ('heldout-20', 'linkedin'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-20', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-20', 'github link'): {'category': 'expected',
                                 'answer': 'https://github.com/example-candidate',
                                 'source': 'rule 2.6: GitHub'},
 ('heldout-21', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-21', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-21', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-21', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-22', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-22', 'first and last name'): {'category': 'expected',
                                         'answer': 'Morgan Example',
                                         'source': 'rule 2.6: full name'},
 ('heldout-22', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-22', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-22', 'please select which office(s) you are interested in.'): {'category': 'drafted',
                                                                          'source': 'rule 2.11: unmatched'},
 ('heldout-22', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-22', 'linkedin'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-22', 'github or personal website'): {'category': 'expected',
                                                'answer': 'https://github.com/example-candidate',
                                                'source': 'rule 2.6: GitHub'},
 ('heldout-22', 'school'): {'category': 'expected', 'answer': 'University of Oxford', 'source': 'rule 2.6: school'},
 ('heldout-22', 'what degree are you pursuing?'): {'category': 'expected',
                                                   'answer': "Bachelor's Degree",
                                                   'source': 'rule 2.6: degree',
                                                   'members': {"associate's degree": 'unselected',
                                                               "bachelor's degree": 'unselected',
                                                               "master's degree": 'unselected',
                                                               'doctor of philosophy (ph.d.)': 'unselected',
                                                               'other': 'unselected'}},
 ('heldout-22', 'what is your graduation date?'): {'category': 'drafted',
                                                   'source': 'rule 2.6: graduation option unavailable'},
 ('heldout-22', 'what is your gpa?'): {'category': 'drafted', 'source': 'rule 2.7: applicant-only fact'},
 ('heldout-22', 'please provide a transcript of your undergraduate studies'): {'category': 'drafted',
                                                                               'source': 'rule 2.7: other file'},
 ('heldout-22', 'if applicable, please provide a recent transcript of your graduate studies'): {'category': 'expected',
                                                                                                'blank': True,
                                                                                                'source': 'rule 2.2: '
                                                                                                          'conditional '
                                                                                                          'follow-up'},
 ('heldout-22', 'are you excited to work in-office five days a week?'): {'category': 'expected',
                                                                         'answer': 'Yes',
                                                                         'source': 'rule 2.6: relocation or office '
                                                                                   'attendance'},
 ('heldout-22', 'are you legally authorized to work in the country where this role is located?'): {'category': 'expected',
                                                                                                   'answer': 'Yes',
                                                                                                   'source': 'rule '
                                                                                                             '2.6: '
                                                                                                             'work '
                                                                                                             'authorization'},
 ('heldout-22', 'will you now or in the future require visa sponsorship to work in the country where this role is located?'): {'category': 'expected',
                                                                                                                               'answer': 'No',
                                                                                                                               'source': 'rule '
                                                                                                                                         '2.6: '
                                                                                                                                         'sponsorship'},
 ('heldout-22', "if you have a deadline from another company, please let us know 1) the company name(s) and 2) the date(s) of your deadline(s), and we'll do our best to move at a pace that works with your timeline."): {'category': 'expected',
                                                                                                                                                                                                                           'blank': True,
                                                                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                                                                     '2.10: '
                                                                                                                                                                                                                                     'open '
                                                                                                                                                                                                                                     'text '
                                                                                                                                                                                                                                     'without '
                                                                                                                                                                                                                                     'one '
                                                                                                                                                                                                                                     'matching '
                                                                                                                                                                                                                                     'template'},
 ('heldout-22', 'how did you hear about decagon?'): {'category': 'expected',
                                                     'answer': 'LinkedIn',
                                                     'source': 'rule 2.8: referral source',
                                                     'members': {'blog or news article': 'unselected',
                                                                 'career center': 'unselected',
                                                                 'company website': 'unselected',
                                                                 'current employee': 'unselected',
                                                                 'event': 'unselected',
                                                                 'linkedin': 'unselected',
                                                                 'other': 'unselected'}},
 ('heldout-22', 'have you attended one of our recent events? if so, please note which event.'): {'category': 'expected',
                                                                                                 'blank': True,
                                                                                                 'source': 'rule 2.10: '
                                                                                                           'open text '
                                                                                                           'without '
                                                                                                           'one '
                                                                                                           'matching '
                                                                                                           'template'},
 ('heldout-23', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-23', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-23', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-23', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-23', 'linkedin'): {'category': 'expected',
                              'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-23', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-23', 'are you legally authorized to work in the country where this role is located?'): {'category': 'expected',
                                                                                                   'answer': 'Yes',
                                                                                                   'source': 'rule '
                                                                                                             '2.6: '
                                                                                                             'work '
                                                                                                             'authorization'},
 ('heldout-23', 'will you now or in the future require visa sponsorship to work in the country this role is located?'): {'category': 'expected',
                                                                                                                         'answer': 'No',
                                                                                                                         'source': 'rule '
                                                                                                                                   '2.6: '
                                                                                                                                   'sponsorship'},
 ('heldout-23', 'what college/university did you attend?'): {'category': 'expected',
                                                             'answer': 'University of Oxford',
                                                             'source': 'rule 2.6: school'},
 ('heldout-23', 'are you excited to work in-office five days a week?'): {'category': 'expected',
                                                                         'answer': 'Yes',
                                                                         'source': 'rule 2.6: relocation or office '
                                                                                   'attendance'},
 ('heldout-23', 'how did you hear about decagon?'): {'category': 'expected',
                                                     'answer': 'LinkedIn',
                                                     'source': 'rule 2.8: referral source'},
 ('heldout-24', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-24', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-24', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-24', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-24', 'anticipated graduation date?'): {'category': 'expected',
                                                  'answer': 'May 2027',
                                                  'source': 'rule 2.6: graduation date'},
 ('heldout-24', 'where did you hear about us from?'): {'category': 'expected',
                                                       'answer': 'LinkedIn',
                                                       'source': 'rule 2.8: referral source'},
 ('heldout-24', 'are you willing to move to new york and work with us in-person?'): {'category': 'expected',
                                                                                     'blank': True,
                                                                                     'source': 'rule 2.10: open text '
                                                                                               'without one matching '
                                                                                               'template'},
 ('heldout-24', 'what is the most exceptional thing you have ever built?'): {'category': 'drafted',
                                                                             'source': 'rule 2.10: open text without '
                                                                                       'one matching template'},
 ('heldout-24', 'tell us about a hobby, passion, or obsession outside of engineering that has unexpectedly shaped how you think or work?'): {'category': 'drafted',
                                                                                                                                             'source': 'rule '
                                                                                                                                                       '2.10: '
                                                                                                                                                       'open '
                                                                                                                                                       'text '
                                                                                                                                                       'without '
                                                                                                                                                       'one '
                                                                                                                                                       'matching '
                                                                                                                                                       'template'},
 ('heldout-24', "at rilla, we're in the early days of building a multi-generational company. we are one of the fastest growing startups in history with extremely ambitious goals to maintain that growth. just like the early days of any highly successful company (early amazon, microsoft, apple, airbnb), we embrace in-person collaboration and working long startup hours. this collective commitment to our input allows us to continue on this trajectory across the organization. how does this excite you?"): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    '2.3: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    'EEO '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    'without '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    'decline '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    'option'},
 ('heldout-24', 'your urls [optional]'): {'category': 'expected',
                                          'answer': 'https://www.linkedin.com/in/example-candidate/',
                                          'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-25', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-25', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-25', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-25', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-25', 'linkedin url'): {'category': 'expected',
                                  'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-25', 'are you willing to move to new york and work with us in-person?'): {'category': 'drafted',
                                                                                     'source': 'rule 2.10: open text '
                                                                                               'without one matching '
                                                                                               'template'},
 ('heldout-25', "how'd you hear about us?"): {'category': 'drafted',
                                              'source': 'rule 2.10: open text without one matching template'},
 ('heldout-25', 'we’re building a multi-generational company at rilla. that means working in person, moving extremely fast, and committing to startup hours, 6 days a week. why does that excite you?'): {'category': 'expected',
                                                                                                                                                                                                          'answer': 'Yes',
                                                                                                                                                                                                          'source': 'rule '
                                                                                                                                                                                                                    '2.6: '
                                                                                                                                                                                                                    'relocation '
                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                    'office '
                                                                                                                                                                                                                    'attendance'},
 ('heldout-25', 'what have you been obsessed with outside of work that shaped who you are professionally?'): {'category': 'drafted',
                                                                                                              'source': 'rule '
                                                                                                                        '2.10: '
                                                                                                                        'open '
                                                                                                                        'text '
                                                                                                                        'without '
                                                                                                                        'one '
                                                                                                                        'matching '
                                                                                                                        'template'},
 ('heldout-25', 'tell us about a time when the stakes were extremely high, and you had no choice but to figure it out. what happened, and how did you move through it?'): {'category': 'drafted',
                                                                                                                                                                           'source': 'rule '
                                                                                                                                                                                     '2.10: '
                                                                                                                                                                                     'open '
                                                                                                                                                                                     'text '
                                                                                                                                                                                     'without '
                                                                                                                                                                                     'one '
                                                                                                                                                                                     'matching '
                                                                                                                                                                                     'template'},
 ('heldout-25', 'what team sports did you play in high school - college?'): {'category': 'expected',
                                                                             'answer': 'University of Oxford',
                                                                             'source': 'rule 2.6: school'},
 ('heldout-25', "what's a situation you faced in your life that only persistence could solve?"): {'category': 'drafted',
                                                                                                  'source': 'rule '
                                                                                                            '2.10: '
                                                                                                            'open text '
                                                                                                            'without '
                                                                                                            'one '
                                                                                                            'matching '
                                                                                                            'template'},
 ('heldout-26', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-26', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-26', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-26', 'additional documents'): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-26', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-26', 'linkedin profile'): {'category': 'expected',
                                      'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-26', 'additional link/website'): {'category': 'expected', 'blank': True, 'source': 'rule 2.11: unmatched'},
 ('heldout-26', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-26', 'are you authorized to work lawfully in the united states for ibotta?'): {'category': 'expected',
                                                                                          'answer': 'No',
                                                                                          'source': 'rule 2.6: work '
                                                                                                    'authorization'},
 ('heldout-26', 'will you now or in the future require ibotta to commence ("sponsor") an immigration case in order to employ you (for example, h-1b or other employment-based immigration case)? this is sometimes called "sponsorship" for an employment-based visa status.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                 'answer': 'Yes',
                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                           '2.6: '
                                                                                                                                                                                                                                                                                           'sponsorship'},
 ('heldout-26', 'have you worked for ibotta previously?'): {'category': 'expected',
                                                            'answer': 'No',
                                                            'source': 'rule 2.6: prior employment at company'},
 ('heldout-26', 'what are your compensation expectations?'): {'category': 'expected',
                                                              'answer': '$90,000 annually',
                                                              'source': 'rule 2.9: salary'},
 ('heldout-26', 'if this position is located in denver, co as hybrid, are you willing to relocate to denver if you are not already local?'): {'category': 'expected',
                                                                                                                                              'answer': 'Yes',
                                                                                                                                              'source': 'rule '
                                                                                                                                                        '2.6: '
                                                                                                                                                        'relocation '
                                                                                                                                                        'or '
                                                                                                                                                        'office '
                                                                                                                                                        'attendance',
                                                                                                                                              'members': {'yes': 'unselected',
                                                                                                                                                          'no': 'unselected',
                                                                                                                                                          'n/a - local to denver': 'unselected'}},
 ('heldout-26', 'how did you hear about us?'): {'category': 'drafted', 'source': 'rule 2.8: no LinkedIn option'},
 ('heldout-26', 'we care about addressing everyone correctly. if you wish to, add your personal pronouns below to share with the hiring team.'): {'category': 'drafted',
                                                                                                                                                  'source': 'rule '
                                                                                                                                                            '2.4: '
                                                                                                                                                            'optional '
                                                                                                                                                            'personal '
                                                                                                                                                            'detail'},
 ('heldout-26', 'education history'): {'category': 'drafted',
                                       'source': 'rule 2.11: unmatched',
                                       'by_label': {'school': {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
                                                    'field of study': {'category': 'drafted',
                                                                       'source': 'rule 2.10: open text without one '
                                                                                 'matching template'},
                                                    'end date': {'category': 'drafted',
                                                                 'source': 'rule 2.11: unmatched'}}},
 ('heldout-26', 'gender'): {'category': 'expected',
                            'members': {'male': 'unselected',
                                        'female': 'unselected',
                                        'decline to self-identify': 'selected'},
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-26', 'race'): {'category': 'expected',
                          'members': {'hispanic or latino': 'unselected',
                                      'white (not hispanic or latino)': 'unselected',
                                      'black or african american (not hispanic or latino)': 'unselected',
                                      'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                      'asian (not hispanic or latino)': 'unselected',
                                      'american indian or alaska native (not hispanic or latino)': 'unselected',
                                      'two or more races (not hispanic or latino)': 'unselected',
                                      'decline to self-identify': 'selected'},
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-26', 'veteran status'): {'category': 'expected',
                                    'members': {'i identify as one or more of the classifications of protected veteran listed above': 'unselected',
                                                'i am not a protected veteran': 'unselected',
                                                'i decline to self-identify for protected veteran status': 'selected'},
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('heldout-27', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-27', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-27', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-27', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-27', 'linkedin?'): {'category': 'expected',
                               'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-27', 'please link your github profile'): {'category': 'expected',
                                                     'answer': 'https://github.com/example-candidate',
                                                     'source': 'rule 2.6: GitHub'},
 ('heldout-27', 'tell us about the most recent user-facing feature you personally shipped. use three bullets'): {'category': 'drafted',
                                                                                                                 'source': 'rule '
                                                                                                                           '2.10: '
                                                                                                                           'open '
                                                                                                                           'text '
                                                                                                                           'without '
                                                                                                                           'one '
                                                                                                                           'matching '
                                                                                                                           'template'},
 ('heldout-27', 'can you work on-site in san francisco during the week?'): {'category': 'expected',
                                                                            'answer': 'Yes',
                                                                            'source': 'rule 2.6: relocation or office '
                                                                                      'attendance'},
 ('heldout-27', 'what can we look at?'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('heldout-27', 'are you authorized to work in the united states?'): {'category': 'expected',
                                                                      'answer': 'No',
                                                                      'source': 'rule 2.6: work authorization',
                                                                      'members': {'yes, but i will need visa sponsorship in the future': 'unselected',
                                                                                  'yes, but i will need a visa transfer': 'unselected',
                                                                                  'yes': 'unselected',
                                                                                  "no, i can't legally work in the us yet": 'unselected'}},
 ('heldout-28', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('heldout-28', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('heldout-28', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('heldout-28', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('heldout-28', 'resume'): {'category': 'expected',
                            'answer': 'morgan-example-resume.pdf',
                            'source': 'rule 1.6: résumé or CV'},
 ('heldout-28', 'replit profile url'): {'category': 'expected',
                                        'blank': True,
                                        'source': 'rule 2.10: open text without one matching template'},
 ('heldout-28', 'linkedin profile url'): {'category': 'expected',
                                          'answer': 'https://www.linkedin.com/in/example-candidate/',
                                          'source': 'rule 2.6: LinkedIn/profile URL'},
 ('heldout-28', 'portfolio url'): {'category': 'expected',
                                   'answer': 'https://example.test/',
                                   'source': 'rule 2.6: website'},
 ('heldout-28', 'github profile url'): {'category': 'expected',
                                        'answer': 'https://github.com/example-candidate',
                                        'source': 'rule 2.6: GitHub'},
 ('heldout-28', 'location'): {'category': 'expected',
                              'answer': 'San Francisco, California',
                              'source': 'rule 2.6: city/current location'},
 ('heldout-28', 'what excites you about replit?'): {'category': 'drafted',
                                                    'source': 'rule 2.10: open text without one matching template'},
 ('heldout-28', 'if you want to share something you built with replit please share below.'): {'category': 'expected',
                                                                                              'blank': True,
                                                                                              'source': 'rule 2.10: '
                                                                                                        'open text '
                                                                                                        'without one '
                                                                                                        'matching '
                                                                                                        'template'},
 ('heldout-28', 'how many years of relevant professional experience do you have?'): {'category': 'expected',
                                                                                     'answer': '1-2 years',
                                                                                     'source': 'rule 2.6: years of '
                                                                                               'experience',
                                                                                     'members': {'1-2 years': 'unselected',
                                                                                                 '3-5 years': 'unselected',
                                                                                                 '6-8 years': 'unselected',
                                                                                                 '8+': 'unselected'}},
 ('heldout-28', 'what is your desired salary range?'): {'category': 'expected',
                                                        'answer': '$90,000 annually',
                                                        'source': 'rule 2.9: salary'},
 ('heldout-28', 'are you able to work from our foster city, ca hq 3 days per week?'): {'category': 'expected',
                                                                                       'answer': 'Yes',
                                                                                       'source': 'rule 2.6: relocation '
                                                                                                 'or office '
                                                                                                 'attendance'},
 ('heldout-28', 'if not currently in the bay area, are you willing to relocate near our foster city, ca office?'): {'category': 'drafted',
                                                                                                                    'source': 'rule '
                                                                                                                              '2.2: '
                                                                                                                              'conditional '
                                                                                                                              'follow-up'},
 ('heldout-28', 'are you at least 18 years of age?'): {'category': 'expected',
                                                       'answer': 'Yes',
                                                       'source': 'rule 2.6: at least 18'},
 ('heldout-28', 'are you legally authorized to work in the united states?'): {'category': 'expected',
                                                                              'answer': 'No',
                                                                              'source': 'rule 2.6: work authorization'},
 ('heldout-28', 'will you now, or in the future, require sponsorship for employment visa status (e.g. h-1b visa status)?'): {'category': 'expected',
                                                                                                                             'answer': 'Yes',
                                                                                                                             'source': 'rule '
                                                                                                                                       '2.6: '
                                                                                                                                       'sponsorship'},
 ('heldout-28', 'gender'): {'category': 'expected',
                            'members': {'male': 'unselected',
                                        'female': 'unselected',
                                        'decline to self-identify': 'selected'},
                            'decline': True,
                            'source': 'rule 2.3: EEO decline'},
 ('heldout-28', 'race'): {'category': 'expected',
                          'members': {'hispanic or latino': 'unselected',
                                      'white (not hispanic or latino)': 'unselected',
                                      'black or african american (not hispanic or latino)': 'unselected',
                                      'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                      'asian (not hispanic or latino)': 'unselected',
                                      'american indian or alaska native (not hispanic or latino)': 'unselected',
                                      'two or more races (not hispanic or latino)': 'unselected',
                                      'decline to self-identify': 'selected'},
                          'decline': True,
                          'source': 'rule 2.3: EEO decline'},
 ('heldout-28', 'veteran status'): {'category': 'expected',
                                    'members': {'i identify as one or more of the classifications of protected veteran listed above': 'unselected',
                                                'i am not a protected veteran': 'unselected',
                                                'i decline to self-identify for protected veteran status': 'selected'},
                                    'decline': True,
                                    'source': 'rule 2.3: EEO decline'},
 ('public-01', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-01', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-01', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-01', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-01', 'location (city)'): {'category': 'expected',
                                    'answer': 'San Francisco, California',
                                    'source': 'rule 2.6: city/current location'},
 ('public-01', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-01', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-01', 'other website'): {'category': 'expected',
                                  'blank': True,
                                  'source': 'rule 2.4: optional personal detail'},
 ('public-01', 'why do you want to join figma?'): {'category': 'expected',
                                                   'answer_prefix': 'I want to join {company} as a {role} because the '
                                                                    'team builds',
                                                   'source': 'rule 2.10: essay why_company'},
 ('public-01', 'pronouns'): {'category': 'expected', 'blank': True, 'source': 'rule 2.4: optional personal detail'},
 ('public-01', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-01', 'from where do you intend to work?'): {'category': 'drafted',
                                                      'source': 'rule 2.10: open text without one matching template'},
 ('public-01', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('public-01', 'are you authorized to work in the country for which you applied?'): {'category': 'expected',
                                                                                     'answer': 'Yes',
                                                                                     'source': 'rule 2.6: work '
                                                                                               'authorization'},
 ('public-01', 'have you ever worked for figma before, as an employee or a contractor/consultant?'): {'category': 'expected',
                                                                                                      'answer': 'No',
                                                                                                      'source': 'rule '
                                                                                                                '2.6: '
                                                                                                                'prior '
                                                                                                                'employment '
                                                                                                                'at '
                                                                                                                'company'},
 ('public-01', 'gender'): {'category': 'expected', 'blank': True, 'source': 'rule 2.3: EEO without decline option'},
 ('public-01', 'are you hispanic/latino?'): {'category': 'expected',
                                             'blank': True,
                                             'source': 'rule 2.3: EEO without decline option'},
 ('public-01', 'veteran status'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.3: EEO without decline option'},
 ('public-02', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-02', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-02', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-02', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-02', 'location (city)'): {'category': 'expected',
                                    'answer': 'San Francisco, California',
                                    'source': 'rule 2.6: city/current location'},
 ('public-02', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-02', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-02', 'legal name (if different than above)'): {'category': 'expected',
                                                         'blank': True,
                                                         'source': 'rule 2.2: conditional follow-up'},
 ('public-02', 'how did you hear about this job?'): {'category': 'expected',
                                                     'answer': 'LinkedIn',
                                                     'source': 'rule 2.8: referral source'},
 ('public-02', 'would you like to include your linkedin profile, personal website or blog?'): {'category': 'expected',
                                                                                               'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                                               'source': 'rule 2.6: '
                                                                                                         'LinkedIn/profile '
                                                                                                         'URL'},
 ('public-02', 'do you now or will you in the future require immigration sponsorship to work at cloudflare?'): {'category': 'expected',
                                                                                                                'answer': 'No',
                                                                                                                'source': 'rule '
                                                                                                                          '2.6: '
                                                                                                                          'sponsorship'},
 ('public-02', "please review and acknowledge cloudflare's candidate privacy policy (cloudflare.com/candidate-privacy-notice/)."): {'category': 'expected',
                                                                                                                                    'members': {'acknowledge/confirm': 'selected'},
                                                                                                                                    'source': 'rule '
                                                                                                                                              '2.5: '
                                                                                                                                              'consent'},
 ('public-02', 'gender'): {'category': 'expected', 'blank': True, 'source': 'rule 2.3: EEO without decline option'},
 ('public-02', 'are you hispanic/latino?'): {'category': 'expected',
                                             'blank': True,
                                             'source': 'rule 2.3: EEO without decline option'},
 ('public-02', 'veteran status'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.3: EEO without decline option'},
 ('public-03', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-03', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-03', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('public-03', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-03', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-03', 'location (city)'): {'category': 'expected',
                                    'answer': 'San Francisco, California',
                                    'source': 'rule 2.6: city/current location'},
 ('public-03', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-03', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-03', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-03', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('public-03', 'are you open to working in person in our san francisco or new york office 3 times a week?'): {'category': 'expected',
                                                                                                              'answer': 'Yes',
                                                                                                              'source': 'rule '
                                                                                                                        '2.6: '
                                                                                                                        'relocation '
                                                                                                                        'or '
                                                                                                                        'office '
                                                                                                                        'attendance'},
 ('public-03', 'are you currently bound by any agreements with a current or former employer that may restrict your ability to work for scale ai or perform the duties of the position for which you are applying? this includes, but is not limited to, non-compete agreements, non-solicitation agreements, confidentiality or non-disclosure agreements, or any other contractual obligations that could limit your employment activities.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                 'answer': 'No',
                                                                                                                                                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           '2.6: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'restrictive '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'agreement'},
 ('public-03', 'if yes, please provide further explanation below.'): {'category': 'expected',
                                                                      'blank': True,
                                                                      'source': 'rule 2.2: conditional follow-up'},
 ('public-03', 'are you legally authorized to work in the country where the job is located?'): {'category': 'expected',
                                                                                                'answer': 'Yes',
                                                                                                'source': 'rule 2.6: '
                                                                                                          'work '
                                                                                                          'authorization'},
 ('public-03', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'category': 'expected',
                                                                                                                                                                   'answer': 'Yes',
                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                             '2.6: '
                                                                                                                                                                             'work '
                                                                                                                                                                             'authorization'},
 ('public-03', 'who is your current or most recent employer?'): {'category': 'expected',
                                                                 'answer': 'Example Labs',
                                                                 'source': 'rule 2.6: current employer'},
 ('public-03', 'what is your current or most recent job title?'): {'category': 'expected',
                                                                   'answer': 'Engineer',
                                                                   'source': 'rule 2.6: current title'},
 ('public-03', 'gender'): {'category': 'expected', 'blank': True, 'source': 'rule 2.3: EEO without decline option'},
 ('public-03', 'are you hispanic/latino?'): {'category': 'expected',
                                             'blank': True,
                                             'source': 'rule 2.3: EEO without decline option'},
 ('public-03', 'veteran status'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.3: EEO without decline option'},
 ('public-04', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-04', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-04', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-04', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-04', 'location (city)'): {'category': 'expected',
                                    'answer': 'San Francisco, California',
                                    'source': 'rule 2.6: city/current location'},
 ('public-04', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-04', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-04', 'school'): {'category': 'drafted', 'source': 'rule 2.6: school option unavailable'},
 ('public-04', 'degree'): {'category': 'drafted', 'source': 'rule 2.6: degree option ambiguous/unavailable'},
 ('public-04', 'who is your current or previous employer?'): {'category': 'expected',
                                                              'answer': 'Example Labs',
                                                              'source': 'rule 2.6: current employer'},
 ('public-04', 'what is your current or previous job title?'): {'category': 'expected',
                                                                'answer': 'Engineer',
                                                                'source': 'rule 2.6: current title'},
 ('public-04', 'please select the country where you currently reside.'): {'category': 'expected',
                                                                          'answer': 'United States',
                                                                          'source': 'rule 2.6: country of residence'},
 ('public-04', 'please select the country or countries you anticipate working in for the role in which you are applying.'): {'category': 'drafted',
                                                                                                                             'source': 'rule '
                                                                                                                                       '2.11: '
                                                                                                                                       'unmatched'},
 ('public-04', 'are you authorized to work in the location(s) you selected in your previous response?'): {'category': 'expected',
                                                                                                          'answer': 'Yes',
                                                                                                          'source': 'rule '
                                                                                                                    '2.6: '
                                                                                                                    'work '
                                                                                                                    'authorization'},
 ('public-04', 'will you require stripe to sponsor you for a work permit now or in the future for the location(s) you selected in in your previous response?'): {'category': 'expected',
                                                                                                                                                                 'answer': 'No',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'sponsorship'},
 ('public-04', 'if this role offers the option to work from a remote location, do you plan to work remotely?'): {'category': 'drafted',
                                                                                                                 'source': 'rule '
                                                                                                                           '2.11: '
                                                                                                                           'unmatched'},
 ('public-04', 'have you ever been employed by stripe or a stripe affiliate?'): {'category': 'expected',
                                                                                 'answer': 'No',
                                                                                 'source': 'rule 2.6: prior employment '
                                                                                           'at company'},
 ('public-04', 'do you opt-in to receive whatsapp messages from stripe recruiting?'): {'category': 'expected',
                                                                                       'answer': 'No',
                                                                                       'source': 'rule 2.5: consent'},
 ('public-04', 'if located in the us, in what city and state do you reside?'): {'category': 'drafted',
                                                                                'source': 'rule 2.10: open text '
                                                                                          'without one matching '
                                                                                          'template'},
 ('public-04', 'gender'): {'category': 'expected', 'blank': True, 'source': 'rule 2.3: EEO without decline option'},
 ('public-04', 'are you hispanic/latino?'): {'category': 'expected',
                                             'blank': True,
                                             'source': 'rule 2.3: EEO without decline option'},
 ('public-04', 'veteran status'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.3: EEO without decline option'},
 ('public-05', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-05', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-05', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('public-05', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-05', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-05', 'location (city)'): {'category': 'expected',
                                    'answer': 'San Francisco, California',
                                    'source': 'rule 2.6: city/current location'},
 ('public-05', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-05', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-05', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-05', 'why have you chosen to apply to airbnb?'): {'category': 'expected',
                                                            'answer_prefix': 'I want to join {company} as a {role} '
                                                                             'because the team builds',
                                                            'source': 'rule 2.10: essay why_company'},
 ('public-05', 'are you based in japan?'): {'category': 'expected',
                                            'answer': 'No',
                                            'source': 'rule 2.6: named non-US country'},
 ('public-05', 'are you legally authorized to work in the country where the job is located?'): {'category': 'expected',
                                                                                                'answer': 'Yes',
                                                                                                'source': 'rule 2.6: '
                                                                                                          'work '
                                                                                                          'authorization'},
 ('public-05', 'consent to privacy notice (japan)'): {'category': 'expected',
                                                      'answer': 'Yes',
                                                      'source': 'rule 2.5: consent'},
 ('public-05', 'gender'): {'category': 'drafted', 'source': 'rule 2.3: EEO without decline option'},
 ('public-05', 'will you now or in the future require company sponsorship to retain or extend your work authorization in the country where the job is located?'): {'category': 'expected',
                                                                                                                                                                   'answer': 'Yes',
                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                             '2.6: '
                                                                                                                                                                             'work '
                                                                                                                                                                             'authorization'},
 ('public-05', 'are you currently subject to any non-compete or non-solicitation agreement that would impact your ability to work at airbnb or prevent you from accepting a job offer from airbnb?'): {'category': 'expected',
                                                                                                                                                                                                       'answer': 'No',
                                                                                                                                                                                                       'source': 'rule '
                                                                                                                                                                                                                 '2.6: '
                                                                                                                                                                                                                 'restrictive '
                                                                                                                                                                                                                 'agreement'},
 ('public-05', 'are you currently or have you ever worked for airbnb in any capacity? this could include, but is not limited to, a full-time employee, intern, apprentice, or contingent worker.'): {'category': 'expected',
                                                                                                                                                                                                     'answer': 'No',
                                                                                                                                                                                                     'source': 'rule '
                                                                                                                                                                                                               '2.6: '
                                                                                                                                                                                                               'prior '
                                                                                                                                                                                                               'employment '
                                                                                                                                                                                                               'at '
                                                                                                                                                                                                               'company'},
 ('public-06', 'first name'): {'category': 'expected', 'answer': 'Morgan', 'source': 'rule 2.6: first name'},
 ('public-06', 'last name'): {'category': 'expected', 'answer': 'Example', 'source': 'rule 2.6: last name'},
 ('public-06', 'preferred first name'): {'category': 'expected', 'answer': 'Mo', 'source': 'rule 2.6: preferred name'},
 ('public-06', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-06', 'phone'): {'category': 'expected',
                          'by_label': {'country': {'category': 'expected',
                                                   'answer': 'United States +1',
                                                   'source': 'rule 2.6: phone dialing country'},
                                       'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}},
                          'source': 'rule 1.3: several non-group controls'},
 ('public-06', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-06', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-06', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('public-06', 'i certify that the information provided in this application is true and correct to the best of my knowledge. i understand that any false statements or omissions may result in disqualification from employment consideration or, if employed, in termination.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                   'source': 'rule '
                                                                                                                                                                                                                                                                                             '2.1: '
                                                                                                                                                                                                                                                                                             'certification '
                                                                                                                                                                                                                                                                                             'or '
                                                                                                                                                                                                                                                                                             'attestation'},
 ('public-06', 'i understand my application will be processed in accordance with datadog’s candidate privacy policy.'): {'category': 'expected',
                                                                                                                         'answer': 'Yes',
                                                                                                                         'source': 'rule '
                                                                                                                                   '2.5: '
                                                                                                                                   'consent'},
 ('public-06', 'are you legally authorised to work full-time in the country where this job is based?'): {'category': 'expected',
                                                                                                         'answer': 'Yes',
                                                                                                         'source': 'rule '
                                                                                                                   '2.6: '
                                                                                                                   'work '
                                                                                                                   'authorization'},
 ('public-06', 'in what cities are you available to work?'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('public-06', 'please select all the languages you speak fluently.'): {'category': 'expected',
                                                                        'answer': 'English',
                                                                        'source': 'rule 2.6: languages spoken'},
 ('public-06', 'how did you hear about this opportunity?'): {'category': 'drafted',
                                                             'source': 'rule 2.8: no LinkedIn option'},
 ('public-06', 'gender'): {'category': 'expected', 'blank': True, 'source': 'rule 2.3: EEO without decline option'},
 ('public-06', 'are you hispanic/latino?'): {'category': 'expected',
                                             'blank': True,
                                             'source': 'rule 2.3: EEO without decline option'},
 ('public-06', 'veteran status'): {'category': 'expected',
                                   'blank': True,
                                   'source': 'rule 2.3: EEO without decline option'},
 ('public-07', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-07', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-07', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-07', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-07', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-07', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-07', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-07', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-07', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-07', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-07', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-07', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-07', 'are you legally authorized to work in the country for which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'Yes',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization',
                                                                                                  'members': {'yes': 'unselected',
                                                                                                              'no': 'unselected'}},
 ('public-07', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'sponsorship',
                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                 'no': 'unselected'}},
 ('public-07', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'category': 'drafted',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'school '
                                                                                                                                                                           'option '
                                                                                                                                                                           'unavailable'},
 ('public-07', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-07', 'what has been your favorite project or proudest accomplishment? why?'): {'category': 'expected',
                                                                                         'answer_prefix': 'At Example '
                                                                                                          'Labs I '
                                                                                                          'designed '
                                                                                                          'and shipped '
                                                                                                          'an internal '
                                                                                                          'reporting',
                                                                                         'source': 'rule 2.10: essay '
                                                                                                   'project'},
 ('public-07', 'why do you want to work at palantir?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('public-07', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-07', 'are you a singapore citizen?'): {'category': 'expected',
                                                 'answer': 'No',
                                                 'source': 'rule 2.6: named non-US country',
                                                 'members': {'yes': 'unselected', 'no': 'unselected'}},
 ('public-07', 'are you a singapore permanent resident?'): {'category': 'expected',
                                                            'answer': 'No',
                                                            'source': 'rule 2.6: named non-US country',
                                                            'members': {'yes': 'unselected', 'no': 'unselected'}},
 ('public-07', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-08', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-08', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-08', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-08', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-08', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-08', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-08', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-08', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-08', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-08', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-08', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-08', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-08', 'are you legally authorized to work in the country for which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'Yes',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization',
                                                                                                  'members': {'yes': 'unselected',
                                                                                                              'no': 'unselected'}},
 ('public-08', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'sponsorship',
                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                 'no': 'unselected'}},
 ('public-08', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'category': 'drafted',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'school '
                                                                                                                                                                           'option '
                                                                                                                                                                           'unavailable'},
 ('public-08', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-08', 'what has been your favorite project or proudest accomplishment? why?'): {'category': 'expected',
                                                                                         'answer_prefix': 'At Example '
                                                                                                          'Labs I '
                                                                                                          'designed '
                                                                                                          'and shipped '
                                                                                                          'an internal '
                                                                                                          'reporting',
                                                                                         'source': 'rule 2.10: essay '
                                                                                                   'project'},
 ('public-08', 'why do you want to work at palantir?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('public-08', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-08', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-08', 'palantir technologies has my consent to contact me about future job opportunities.'): {'category': 'expected',
                                                                                                       'members': {'palantir technologies has my consent to contact me about future job opportunities.': 'unselected'},
                                                                                                       'source': 'rule '
                                                                                                                 '2.5: '
                                                                                                                 'consent'},
 ('public-09', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-09', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-09', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-09', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-09', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-09', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-09', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-09', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-09', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-09', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-09', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-09', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-09', 'are you legally authorized to work in the country for which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'Yes',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization',
                                                                                                  'members': {'yes': 'unselected',
                                                                                                              'no': 'unselected'}},
 ('public-09', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'sponsorship',
                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                 'no': 'unselected'}},
 ('public-09', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'category': 'drafted',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'school '
                                                                                                                                                                           'option '
                                                                                                                                                                           'unavailable'},
 ('public-09', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-09', 'do you currently hold an active us security clearance?'): {'category': 'expected',
                                                                           'answer': 'No',
                                                                           'source': 'rule 2.6: security clearance',
                                                                           'members': {'yes': 'unselected',
                                                                                       'no': 'unselected'}},
 ('public-09', 'are you eligible to obtain the security clearance specified in the job description? please see https://state.gov/security-clearances for further details on security clearance requirements.'): {'category': 'expected',
                                                                                                                                                                                                                 'answer': 'Yes',
                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                           '2.6: '
                                                                                                                                                                                                                           'security '
                                                                                                                                                                                                                           'clearance',
                                                                                                                                                                                                                 'members': {'yes': 'unselected',
                                                                                                                                                                                                                             'no': 'unselected'}},
 ('public-09', 'what has been your favorite project or proudest accomplishment? why?'): {'category': 'expected',
                                                                                         'answer_prefix': 'At Example '
                                                                                                          'Labs I '
                                                                                                          'designed '
                                                                                                          'and shipped '
                                                                                                          'an internal '
                                                                                                          'reporting',
                                                                                         'source': 'rule 2.10: essay '
                                                                                                   'project'},
 ('public-09', 'why do you want to work at palantir?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('public-09', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-09', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-09', 'veteran status'): {'category': 'expected',
                                   'answer': 'I decline to self-identify for protected veteran status',
                                   'decline': True,
                                   'source': 'rule 2.3: EEO decline'},
 ('public-09', 'disability status'): {'category': 'expected',
                                      'answer': 'I do not want to answer',
                                      'decline': True,
                                      'source': 'rule 2.3: EEO decline'},
 ('public-10', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-10', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-10', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-10', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-10', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-10', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-10', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-10', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-10', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-10', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-10', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-10', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-10', 'are you legally authorized to work in the country for which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'Yes',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization',
                                                                                                  'members': {'yes': 'unselected',
                                                                                                              'no': 'unselected'}},
 ('public-10', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'sponsorship',
                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                 'no': 'unselected'}},
 ('public-10', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'category': 'drafted',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'school '
                                                                                                                                                                           'option '
                                                                                                                                                                           'unavailable'},
 ('public-10', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-10', 'do you currently hold an active us security clearance?'): {'category': 'expected',
                                                                           'answer': 'No',
                                                                           'source': 'rule 2.6: security clearance',
                                                                           'members': {'yes': 'unselected',
                                                                                       'no': 'unselected'}},
 ('public-10', 'are you eligible to obtain the security clearance specified in the job description? please see https://state.gov/security-clearances for further details on security clearance requirements.'): {'category': 'expected',
                                                                                                                                                                                                                 'answer': 'Yes',
                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                           '2.6: '
                                                                                                                                                                                                                           'security '
                                                                                                                                                                                                                           'clearance',
                                                                                                                                                                                                                 'members': {'yes': 'unselected',
                                                                                                                                                                                                                             'no': 'unselected'}},
 ('public-10', 'what has been your favorite project or proudest accomplishment? why?'): {'category': 'expected',
                                                                                         'answer_prefix': 'At Example '
                                                                                                          'Labs I '
                                                                                                          'designed '
                                                                                                          'and shipped '
                                                                                                          'an internal '
                                                                                                          'reporting',
                                                                                         'source': 'rule 2.10: essay '
                                                                                                   'project'},
 ('public-10', 'why do you want to work at palantir?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('public-10', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-10', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-10', 'veteran status'): {'category': 'expected',
                                   'answer': 'I decline to self-identify for protected veteran status',
                                   'decline': True,
                                   'source': 'rule 2.3: EEO decline'},
 ('public-10', 'disability status'): {'category': 'expected',
                                      'answer': 'I do not want to answer',
                                      'decline': True,
                                      'source': 'rule 2.3: EEO decline'},
 ('public-11', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-11', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-11', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-11', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-11', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-11', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-11', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-11', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-11', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-11', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-11', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-11', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-11', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-11', 'tell us your story. how did you get to where you are today? include the jobs, training, and turning points that shaped you.'): {'category': 'expected',
                                                                                                                                                'answer_prefix': 'I '
                                                                                                                                                                 'studied '
                                                                                                                                                                 'Computer '
                                                                                                                                                                 'Science '
                                                                                                                                                                 'at '
                                                                                                                                                                 'the '
                                                                                                                                                                 'University '
                                                                                                                                                                 'of '
                                                                                                                                                                 'Oxford '
                                                                                                                                                                 'and '
                                                                                                                                                                 'h',
                                                                                                                                                'source': 'rule '
                                                                                                                                                          '2.10: '
                                                                                                                                                          'essay '
                                                                                                                                                          'story'},
 ('public-11', 'how does your technical background and skillset align with this opportunity?'): {'category': 'expected',
                                                                                                 'answer_prefix': 'I '
                                                                                                                  'am '
                                                                                                                  'strongest '
                                                                                                                  'at '
                                                                                                                  'turning '
                                                                                                                  'loosely '
                                                                                                                  'defined '
                                                                                                                  'internal '
                                                                                                                  'requests ',
                                                                                                 'source': 'rule 2.10: '
                                                                                                           'essay '
                                                                                                           'strengths'},
 ('public-11', 'walk us through a particular project that you designed, initiated, and saw through to completion. this can be big or small, technical or non-technical. give us a view into how you approach identifying and solving a problem.'): {'category': 'expected',
                                                                                                                                                                                                                                                    'answer_prefix': 'At '
                                                                                                                                                                                                                                                                     'Example '
                                                                                                                                                                                                                                                                     'Labs '
                                                                                                                                                                                                                                                                     'I '
                                                                                                                                                                                                                                                                     'designed '
                                                                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                                                                     'shipped '
                                                                                                                                                                                                                                                                     'an '
                                                                                                                                                                                                                                                                     'internal '
                                                                                                                                                                                                                                                                     'reporting',
                                                                                                                                                                                                                                                    'source': 'rule '
                                                                                                                                                                                                                                                              '2.10: '
                                                                                                                                                                                                                                                              'essay '
                                                                                                                                                                                                                                                              'project'},
 ('public-11', 'what do you want to be doing a year out from completing the fellowship? how will the american tech fellowship help you get there?'): {'category': 'expected',
                                                                                                                                                      'answer_prefix': 'As '
                                                                                                                                                                       'a '
                                                                                                                                                                       '{role} '
                                                                                                                                                                       'at '
                                                                                                                                                                       '{company} '
                                                                                                                                                                       'I '
                                                                                                                                                                       'would '
                                                                                                                                                                       'most '
                                                                                                                                                                       'like '
                                                                                                                                                                       'to '
                                                                                                                                                                       'work '
                                                                                                                                                                       'on '
                                                                                                                                                                       'the '
                                                                                                                                                                       'to',
                                                                                                                                                      'source': 'rule '
                                                                                                                                                                '2.10: '
                                                                                                                                                                'essay '
                                                                                                                                                                'future'},
 ('public-11', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-11', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-12', 'resume/cv'): {'category': 'expected',
                              'answer': 'morgan-example-resume.pdf',
                              'source': 'rule 1.6: résumé or CV'},
 ('public-12', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-12', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-12', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-12', 'current location'): {'category': 'expected',
                                     'answer': 'San Francisco',
                                     'source': 'rule 2.6: city/current location'},
 ('public-12', 'current company'): {'category': 'expected',
                                    'blank': True,
                                    'source': 'rule 2.10: open text without one matching template'},
 ('public-12', 'linkedin url'): {'category': 'expected',
                                 'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-12', 'github url'): {'category': 'expected',
                               'answer': 'https://github.com/example-candidate',
                               'source': 'rule 2.6: GitHub'},
 ('public-12', 'portfolio url'): {'category': 'expected',
                                  'answer': 'https://example.test/',
                                  'source': 'rule 2.6: website'},
 ('public-12', 'language skill(s) (check all that apply)'): {'category': 'expected',
                                                             'members': {'english (eng)': 'unselected',
                                                                         'spanish (spa)': 'unselected',
                                                                         'french (fra)': 'unselected',
                                                                         'german (deu)': 'unselected',
                                                                         'japanese (jpn)': 'unselected',
                                                                         'cantonese (cant)': 'unselected',
                                                                         'mandarin (man)': 'unselected',
                                                                         'dutch (nld)': 'unselected',
                                                                         'hindi (hin)': 'unselected',
                                                                         'arabic (ara)': 'unselected',
                                                                         'danish (dan)': 'unselected',
                                                                         'turkish (tur)': 'unselected',
                                                                         'portuguese (por)': 'unselected',
                                                                         'hebrew (heb)': 'unselected',
                                                                         'swedish (swe)': 'unselected',
                                                                         'norwegian (nor)': 'unselected',
                                                                         'italian (ita)': 'unselected',
                                                                         'vietnamese (vie)': 'unselected',
                                                                         'tagalog (tgl)': 'unselected',
                                                                         'khmer (khm)': 'unselected',
                                                                         'hmong (hmn)': 'unselected',
                                                                         'telugu (tel)': 'unselected',
                                                                         'bengali (bne)': 'unselected',
                                                                         'marathi (mar)': 'unselected',
                                                                         'urdu (urd)': 'unselected',
                                                                         'gujarati (guj)': 'unselected',
                                                                         'lithuanian (lit)': 'unselected',
                                                                         'korean (kor)': 'unselected',
                                                                         'american sign language (asl)': 'unselected',
                                                                         'british sign language (bsl)': 'unselected',
                                                                         'choose not to disclose': 'unselected',
                                                                         'polish': 'unselected',
                                                                         'other': 'unselected'},
                                                             'source': 'rule 2.6: languages spoken'},
 ('public-12', 'preferred name | what would you like us to call you?'): {'category': 'expected',
                                                                         'answer': 'Mo',
                                                                         'source': 'rule 2.6: preferred name'},
 ('public-12', 'name pronunciation | how do you pronounce your name?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.4: optional personal '
                                                                                   'detail'},
 ('public-12', 'are you legally authorized to work in the country for which you are applying?'): {'category': 'expected',
                                                                                                  'answer': 'Yes',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'work '
                                                                                                            'authorization',
                                                                                                  'members': {'yes': 'unselected',
                                                                                                              'no': 'unselected'}},
 ('public-12', 'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?'): {'category': 'expected',
                                                                                                                     'answer': 'No',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.6: '
                                                                                                                               'sponsorship',
                                                                                                                     'members': {'yes': 'unselected',
                                                                                                                                 'no': 'unselected'}},
 ('public-12', 'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.'): {'category': 'drafted',
                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                           '2.6: '
                                                                                                                                                                           'school '
                                                                                                                                                                           'option '
                                                                                                                                                                           'unavailable'},
 ('public-12', 'please tell us how you heard about this opportunity.'): {'category': 'drafted',
                                                                         'source': 'rule 2.8: no LinkedIn option'},
 ('public-12', 'do you currently hold an active uk security clearance?'): {'category': 'expected',
                                                                           'answer': 'No',
                                                                           'source': 'rule 2.6: security clearance',
                                                                           'members': {'yes': 'unselected',
                                                                                       'no': 'unselected'}},
 ('public-12', 'are you eligible to obtain the security clearance specified in the job description? please see https://www.gov.uk/government/publications/united-kingdom-security-vetting-clearance-levels for further details on security clearance requirements.'): {'category': 'expected',
                                                                                                                                                                                                                                                                       'answer': 'Yes',
                                                                                                                                                                                                                                                                       'source': 'rule '
                                                                                                                                                                                                                                                                                 '2.6: '
                                                                                                                                                                                                                                                                                 'security '
                                                                                                                                                                                                                                                                                 'clearance',
                                                                                                                                                                                                                                                                       'members': {'yes': 'unselected',
                                                                                                                                                                                                                                                                                   'no': 'unselected'}},
 ('public-12', 'how many years of relevant, post college work experience do you have?'): {'category': 'drafted',
                                                                                          'source': 'rule 2.6: school '
                                                                                                    'option '
                                                                                                    'unavailable'},
 ('public-12', 'describe your experience designing and implementing a backend service to support a complex/new user workflow requirement, and/or a way you improved user experience through backend optimizations.'): {'category': 'expected',
                                                                                                                                                                                                                       'answer_prefix': 'At '
                                                                                                                                                                                                                                        'Example '
                                                                                                                                                                                                                                        'Labs '
                                                                                                                                                                                                                                        'I '
                                                                                                                                                                                                                                        'designed '
                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                        'shipped '
                                                                                                                                                                                                                                        'an '
                                                                                                                                                                                                                                        'internal '
                                                                                                                                                                                                                                        'reporting',
                                                                                                                                                                                                                       'source': 'rule '
                                                                                                                                                                                                                                 '2.10: '
                                                                                                                                                                                                                                 'essay '
                                                                                                                                                                                                                                 'project'},
 ('public-12', 'what has been your favorite project or proudest accomplishment? why?'): {'category': 'expected',
                                                                                         'answer_prefix': 'At Example '
                                                                                                          'Labs I '
                                                                                                          'designed '
                                                                                                          'and shipped '
                                                                                                          'an internal '
                                                                                                          'reporting',
                                                                                         'source': 'rule 2.10: essay '
                                                                                                   'project'},
 ('public-12', 'why do you want to work at palantir?'): {'category': 'expected',
                                                         'answer_prefix': 'I want to join {company} as a {role} '
                                                                          'because the team builds',
                                                         'source': 'rule 2.10: essay why_company'},
 ('public-12', 'as part of our interview process, we may use ai notetakers to transcribe conversations for accuracy and efficiency. please see our candidate privacy policy for more information on how we process your data. your decision to opt in or out of this tooling will not impact your candidacy.'): {'category': 'expected',
                                                                                                                                                                                                                                                                                                                 'members': {'yes, i consent': 'selected',
                                                                                                                                                                                                                                                                                                                             'no, i do not consent': 'unselected'},
                                                                                                                                                                                                                                                                                                                 'source': 'rule '
                                                                                                                                                                                                                                                                                                                           '2.5: '
                                                                                                                                                                                                                                                                                                                           'consent'},
 ('public-12', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-12', 'palantir technologies has my consent to contact me about future job opportunities.'): {'category': 'expected',
                                                                                                       'members': {'palantir technologies has my consent to contact me about future job opportunities.': 'unselected'},
                                                                                                       'source': 'rule '
                                                                                                                 '2.5: '
                                                                                                                 'consent'},
 ('public-13', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-13', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-13', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-13', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-13', 'phone'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-13', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-13', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-13', 'website'): {'category': 'expected', 'answer': 'https://example.test/', 'source': 'rule 2.6: website'},
 ('public-13', 'what is your most significant technical achievement?'): {'category': 'expected',
                                                                         'blank': True,
                                                                         'source': 'rule 2.10: open text without one '
                                                                                   'matching template'},
 ('public-13', 'please provide an example or evidence of your exceptional ability.'): {'category': 'drafted',
                                                                                       'source': 'rule 2.10: open text '
                                                                                                 'without one matching '
                                                                                                 'template'},
 ('public-13', 'where can we find samples of your code?'): {'category': 'expected',
                                                            'blank': True,
                                                            'source': 'rule 2.10: open text without one matching '
                                                                      'template'},
 ('public-13', 'where can we find your publications, papers or research?'): {'category': 'expected',
                                                                             'blank': True,
                                                                             'source': 'rule 2.10: open text without '
                                                                                       'one matching template'},
 ('public-13', 'are there areas of research you are particularly interested in? if so, please let us know which areas.'): {'category': 'expected',
                                                                                                                           'blank': True,
                                                                                                                           'source': 'rule '
                                                                                                                                     '2.10: '
                                                                                                                                     'open '
                                                                                                                                     'text '
                                                                                                                                     'without '
                                                                                                                                     'one '
                                                                                                                                     'matching '
                                                                                                                                     'template'},
 ('public-13', 'how many years of relevant experience do you have outside internships/academia?'): {'category': 'drafted',
                                                                                                    'source': 'rule '
                                                                                                              '2.6: '
                                                                                                              'experience '
                                                                                                              'range '
                                                                                                              'unavailable'},
 ('public-13', 'how did you hear about openai?'): {'category': 'expected',
                                                   'blank': True,
                                                   'source': 'rule 2.8: no LinkedIn option'},
 ('public-13', 'are you authorized to work lawfully in the us?'): {'category': 'expected',
                                                                   'answer': 'Yes',
                                                                   'source': 'rule 2.6: work authorization',
                                                                   'members': {'other': 'unselected',
                                                                               'no': 'unselected',
                                                                               'yes': 'unselected'}},
 ('public-13', 'when can you start a new role?'): {'category': 'expected',
                                                   'answer': 'June 1, 2027',
                                                   'source': 'rule 2.6: earliest start date'},
 ('public-13', 'are you able to work from our san francisco hq 3 days per week?'): {'category': 'expected',
                                                                                    'answer': 'Yes',
                                                                                    'source': 'rule 2.6: relocation or '
                                                                                              'office attendance'},
 ('public-13', 'where can we learn more about you?'): {'category': 'expected',
                                                       'blank': True,
                                                       'source': 'rule 2.4: optional personal detail'},
 ('public-13', 'additional information'): {'category': 'expected',
                                           'blank': True,
                                           'source': 'rule 2.10: open text without one matching template'},
 ('public-13', 'applicant arbitration agreement acknowledgement'): {'category': 'expected',
                                                                    'members': {'i acknowledge that i have opened, read, and understood the arbitration agreement. i understand that by submitting my application, i am agreeing to be bound by the terms of the arbitration agreement.': 'selected'},
                                                                    'source': 'rule 2.5: consent'},
 ('public-13', 'i hereby certify that i have not knowingly withheld any information that might adversely affect my chances for employment and that the answers given by me are true and correct to the best of my knowledge. i further certify that i, the undersigned applicant, have personally completed this application. i understand that, to the extent permitted by applicable law, any omission or misstatement of material fact on this application or on any document used to secure employment shall be grounds for rejection of this application or for immediate discharge if i am employed, regardless of the time elapsed before discovery.'): {'category': 'held_for_approval',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          '2.1: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'certification '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          'attestation'},
 ('public-13', 'gender'): {'category': 'expected',
                           'members': {'male': 'unselected',
                                       'female': 'unselected',
                                       'decline to self-identify': 'selected'},
                           'decline': True,
                           'source': 'rule 2.3: EEO decline'},
 ('public-13', 'race'): {'category': 'expected',
                         'members': {'hispanic or latino': 'unselected',
                                     'white (not hispanic or latino)': 'unselected',
                                     'black or african american (not hispanic or latino)': 'unselected',
                                     'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                     'asian (not hispanic or latino)': 'unselected',
                                     'american indian or alaska native (not hispanic or latino)': 'unselected',
                                     'two or more races (not hispanic or latino)': 'unselected',
                                     'decline to self-identify': 'selected'},
                         'decline': True,
                         'source': 'rule 2.3: EEO decline'},
 ('public-13', 'veteran status'): {'category': 'expected',
                                   'members': {'i identify as one or more of the classifications of protected veteran listed above': 'unselected',
                                               'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected'},
                                   'decline': True,
                                   'source': 'rule 2.3: EEO decline'},
 ('public-14', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-14', 'legal name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-14', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-14', 'phone'): {'category': 'expected',
                          'answer': '+14155550139',
                          'source': 'rule 2.6: phone',
                          'members': {'yes - i consent to receiving sms text messages': 'unselected',
                                      'no - i do not consent to receiving sms text messages': 'unselected',
                                      'yes - i consent to receiving whatsapp messages': 'unselected',
                                      'no - i do not consent to receiving whatsapp messages': 'unselected'},
                          'by_label': {'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}}},
 ('public-14', 'where do you plan on working from (for payroll tax purposes)?'): {'category': 'drafted',
                                                                                  'source': 'rule 2.11: unmatched'},
 ('public-14', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-14', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-14', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-14', 'do you have a minimum of 7 years of experience building software?'): {'category': 'drafted',
                                                                                      'source': 'rule 2.6: experience '
                                                                                                'range unavailable'},
 ('public-14', 'do you have a minimum of 5 years of experience building in aws (with terraform)?'): {'category': 'drafted',
                                                                                                     'source': 'rule '
                                                                                                               '2.6: '
                                                                                                               'experience '
                                                                                                               'range '
                                                                                                               'unavailable'},
 ('public-14', 'please elaborate on your experience building software in aws (with terraform)'): {'category': 'drafted',
                                                                                                  'source': 'rule '
                                                                                                            '2.10: '
                                                                                                            'open text '
                                                                                                            'without '
                                                                                                            'one '
                                                                                                            'matching '
                                                                                                            'template'},
 ('public-14', "here's some text encoded in a common format. figure out the correct secret and submit it in the field below. iyevdxnyl2jpbi9lbnygchl0ag9umwokjycncktlzxagdxmgb3v0ig9migdvb2dszsbzzwfyy2ggcmvzdwx0cy4ucgokig9kic1kic9kzxyvdxj [long public content omitted; sha-256 86587c2987a421246bbc2b302b5a3bb9c29ac2df1e9fd8c25672b98ec79f937b]"): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                         'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                   '2.10: '
                                                                                                                                                                                                                                                                                                                                                                   'open '
                                                                                                                                                                                                                                                                                                                                                                   'text '
                                                                                                                                                                                                                                                                                                                                                                   'without '
                                                                                                                                                                                                                                                                                                                                                                   'one '
                                                                                                                                                                                                                                                                                                                                                                   'matching '
                                                                                                                                                                                                                                                                                                                                                                   'template'},
 ('public-14', 'in the above question, we ask you to figure out a secret to prove two things: (1) that you are not a bot auto-applying to the role and (2) that you are able to read and interact with code. with those goals in mind, what are the security properties (if any) of the resulting secret? do we achieve our goals? how could we do so more effectively?'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                            'source': 'rule '
                                                                                                                                                                                                                                                                                                                                                                                      '2.2: '
                                                                                                                                                                                                                                                                                                                                                                                      'conditional '
                                                                                                                                                                                                                                                                                                                                                                                      'follow-up'},
 ('public-14', 'we believe exceptional performance in one area is a good indication of performance in other areas. do you have any examples of exceptional performance you want to highlight?'): {'category': 'expected',
                                                                                                                                                                                                  'blank': True,
                                                                                                                                                                                                  'source': 'rule '
                                                                                                                                                                                                            '2.10: '
                                                                                                                                                                                                            'open '
                                                                                                                                                                                                            'text '
                                                                                                                                                                                                            'without '
                                                                                                                                                                                                            'one '
                                                                                                                                                                                                            'matching '
                                                                                                                                                                                                            'template'},
 ('public-15', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-15', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-15', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-15', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-15', 'cover letter'): {'category': 'expected',
                                 'answer_prefix': 'Dear {company} team, I am applying for the {role} role. I bu',
                                 'source': 'rule 2.10: essay cover_letter'},
 ('public-15', 'github'): {'category': 'expected',
                           'answer': 'https://github.com/example-candidate',
                           'source': 'rule 2.6: GitHub'},
 ('public-15', 'linkedin'): {'category': 'expected',
                             'answer': 'https://www.linkedin.com/in/example-candidate/',
                             'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-15', 'x'): {'category': 'expected',
                      'answer': 'https://x.com/examplecandidate',
                      'source': 'rule 2.6: X or Twitter'},
 ('public-15', 'are you based in a eu or equivalent timezone?'): {'category': 'expected',
                                                                  'answer': 'No',
                                                                  'source': 'rule 2.6: time zone'},
 ('public-15', 'what country are you based in?'): {'category': 'expected',
                                                   'answer': 'United States',
                                                   'source': 'rule 2.6: country of residence'},
 ('public-15', 'notice period'): {'category': 'expected', 'answer': '2 weeks', 'source': 'rule 2.6: notice period'},
 ('public-15', 'what would you want to work on? tell us about the features you would want to implement in your first month.'): {'category': 'expected',
                                                                                                                                'answer_prefix': 'As '
                                                                                                                                                 'a '
                                                                                                                                                 '{role} '
                                                                                                                                                 'at '
                                                                                                                                                 '{company} '
                                                                                                                                                 'I '
                                                                                                                                                 'would '
                                                                                                                                                 'most '
                                                                                                                                                 'like '
                                                                                                                                                 'to '
                                                                                                                                                 'work '
                                                                                                                                                 'on '
                                                                                                                                                 'the '
                                                                                                                                                 'to',
                                                                                                                                'source': 'rule '
                                                                                                                                          '2.10: '
                                                                                                                                          'essay '
                                                                                                                                          'future'},
 ('public-15', 'tell us of a time you had to put your pm hat on to solve a complex product problem.'): {'category': 'expected',
                                                                                                        'answer_prefix': 'When '
                                                                                                                         'our '
                                                                                                                         'reporting '
                                                                                                                         'tool '
                                                                                                                         'kept '
                                                                                                                         'missing '
                                                                                                                         'deadlines, '
                                                                                                                         'I '
                                                                                                                         'interviewe',
                                                                                                        'source': 'rule '
                                                                                                                  '2.10: '
                                                                                                                  'essay '
                                                                                                                  'product'},
 ('public-15', 'what are you extremely good at? what could you teach the team?'): {'category': 'expected',
                                                                                   'answer_prefix': 'I am strongest at '
                                                                                                    'turning loosely '
                                                                                                    'defined internal '
                                                                                                    'requests ',
                                                                                   'source': 'rule 2.10: essay '
                                                                                             'strengths'},
 ('public-15', 'has someone at linear referred you for this role? if so, please include their name here'): {'category': 'expected',
                                                                                                            'blank': True,
                                                                                                            'source': 'rule '
                                                                                                                      '2.10: '
                                                                                                                      'open '
                                                                                                                      'text '
                                                                                                                      'without '
                                                                                                                      'one '
                                                                                                                      'matching '
                                                                                                                      'template'},
 ('public-16', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-16', 'full name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-16', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-16', 'phone'): {'category': 'expected',
                          'answer': '+14155550139',
                          'source': 'rule 2.6: phone',
                          'members': {'yes - i consent to receiving text messages': 'unselected',
                                      'no - i do not consent to receiving text messages': 'unselected'},
                          'by_label': {'phone': {'category': 'expected',
                                                 'answer': '+14155550139',
                                                 'source': 'rule 2.6: phone'}}},
 ('public-16', 'location'): {'category': 'expected',
                             'answer': 'San Francisco, California',
                             'source': 'rule 2.6: city/current location'},
 ('public-16', 'linkedin profile'): {'category': 'expected',
                                     'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-16', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-16', 'cover letter'): {'category': 'expected', 'blank': True, 'source': 'rule 1.6: optional cover letter'},
 ('public-16', "i understand that all employees for this position will be expected to be available for meetings and impromptu communication during quora's “coordination hours” (mon-fri, 9am-3pm pacific time)."): {'category': 'drafted',
                                                                                                                                                                                                                     'source': 'rule '
                                                                                                                                                                                                                               '2.11: '
                                                                                                                                                                                                                               'unmatched'},
 ('public-16', 'what is your preferred programming language for your interviews (you can change this later)?'): {'category': 'expected',
                                                                                                                 'answer': 'Python',
                                                                                                                 'source': 'rule '
                                                                                                                           '2.6: '
                                                                                                                           'preferred '
                                                                                                                           'programming '
                                                                                                                           'language',
                                                                                                                 'members': {'c++': 'unselected',
                                                                                                                             'java': 'unselected',
                                                                                                                             'python': 'unselected'}},
 ('public-16', 'in which of the following employment eligible countries (https://www.careers.quora.com/eligible-countries) are you seeking to work, if hired?'): {'category': 'drafted',
                                                                                                                                                                  'source': 'rule '
                                                                                                                                                                            '2.11: '
                                                                                                                                                                            'unmatched'},
 ('public-16', 'if you selected "other", please provide additional information.'): {'category': 'expected',
                                                                                    'blank': True,
                                                                                    'source': 'rule 2.2: conditional '
                                                                                              'follow-up'},
 ('public-16', 'are you legally authorized to work in that country?'): {'category': 'expected',
                                                                        'answer': 'Yes',
                                                                        'source': 'rule 2.6: work authorization'},
 ('public-16', 'will you now or in the future require sponsorship for employment visa status?'): {'category': 'expected',
                                                                                                  'answer': 'No',
                                                                                                  'source': 'rule 2.6: '
                                                                                                            'sponsorship'},
 ('public-16', 'how did you find out about this opportunity?'): {'category': 'expected',
                                                                 'blank': True,
                                                                 'source': 'rule 2.10: open text without one matching '
                                                                           'template'},
 ('public-16', "any additional information you'd like to share?"): {'category': 'expected',
                                                                    'blank': True,
                                                                    'source': 'rule 2.10: open text without one '
                                                                              'matching template'},
 ('public-16', 'how would you describe your gender identity?'): {'category': 'expected',
                                                                 'blank': True,
                                                                 'source': 'rule 2.3: EEO without decline option'},
 ('public-16', 'what race and/or ethnic identities do you identify with? (please select all that apply)'): {'category': 'expected',
                                                                                                            'blank': True,
                                                                                                            'source': 'rule '
                                                                                                                      '2.3: '
                                                                                                                      'EEO '
                                                                                                                      'without '
                                                                                                                      'decline '
                                                                                                                      'option'},
 ('public-16', 'us candidates only: are you a veteran/have you served in the military?'): {'category': 'expected',
                                                                                           'blank': True,
                                                                                           'source': 'rule 2.3: EEO '
                                                                                                     'without decline '
                                                                                                     'option'},
 ('public-16', 'us candidates only: do you live with a disability (as outlined in the americans with disabilities act)?'): {'category': 'expected',
                                                                                                                            'blank': True,
                                                                                                                            'source': 'rule '
                                                                                                                                      '2.3: '
                                                                                                                                      'EEO '
                                                                                                                                      'without '
                                                                                                                                      'decline '
                                                                                                                                      'option'},
 ('public-17', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-17', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-17', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-17', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-17', 'location'): {'category': 'expected',
                             'answer': 'San Francisco, California',
                             'source': 'rule 2.6: city/current location'},
 ('public-17', 'linkedin'): {'category': 'expected',
                             'answer': 'https://www.linkedin.com/in/example-candidate/',
                             'source': 'rule 2.6: LinkedIn/profile URL'},
 ('public-17', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-17', 'are you authorized to work in the country you currently reside in?'): {'category': 'expected',
                                                                                       'answer': 'Yes',
                                                                                       'source': 'rule 2.6: work '
                                                                                                 'authorization',
                                                                                       'members': {'yes': 'unselected',
                                                                                                   'no': 'unselected'}},
 ('public-17', 'do you, now or in the future, require sponorship to work in the country you currently reside in?'): {'category': 'drafted',
                                                                                                                     'source': 'rule '
                                                                                                                               '2.11: '
                                                                                                                               'unmatched'},
 ('public-17', "in a few words, what is the favourite internal application you've built?"): {'category': 'expected',
                                                                                             'answer_prefix': 'At '
                                                                                                              'Example '
                                                                                                              'Labs I '
                                                                                                              'designed '
                                                                                                              'and '
                                                                                                              'shipped '
                                                                                                              'an '
                                                                                                              'internal '
                                                                                                              'reporting',
                                                                                             'source': 'rule 2.10: '
                                                                                                       'essay project'},
 ('public-17', 'if you have a portfolio, github, or other project showcases, please share a link below.'): {'category': 'expected',
                                                                                                            'answer': 'https://github.com/example-candidate',
                                                                                                            'source': 'rule '
                                                                                                                      '2.6: '
                                                                                                                      'GitHub'},
 ('public-18', ''): {'category': 'expected', 'blank': True, 'source': 'rule 2.7: other file'},
 ('public-18', 'name'): {'category': 'expected', 'answer': 'Morgan Example', 'source': 'rule 2.6: full name'},
 ('public-18', 'email'): {'category': 'expected', 'answer': 'morgan@example.test', 'source': 'rule 2.6: email'},
 ('public-18', 'phone number'): {'category': 'expected', 'answer': '+14155550139', 'source': 'rule 2.6: phone'},
 ('public-18', 'resume'): {'category': 'expected',
                           'answer': 'morgan-example-resume.pdf',
                           'source': 'rule 1.6: résumé or CV'},
 ('public-18', 'location'): {'category': 'expected',
                             'answer': 'San Francisco, California',
                             'source': 'rule 2.6: city/current location'},
 ('public-18', 'will you now or in the future require sponsorship for employment visa status in the united states?'): {'category': 'expected',
                                                                                                                       'answer': 'No',
                                                                                                                       'source': 'rule '
                                                                                                                                 '2.6: '
                                                                                                                                 'sponsorship'},
 ('public-18', 'are you able to come into the office four days per week?'): {'category': 'expected',
                                                                             'answer': 'Yes',
                                                                             'source': 'rule 2.6: relocation or office '
                                                                                       'attendance'},
 ('public-18', 'what are the most interesting aspects of perplexity that you are excited to work on?'): {'category': 'expected',
                                                                                                         'answer': 'Yes',
                                                                                                         'source': 'rule '
                                                                                                                   '2.6: '
                                                                                                                   'relocation '
                                                                                                                   'or '
                                                                                                                   'office '
                                                                                                                   'attendance'},
 ('public-18', 'how do you use ai in your day-to-day work? what are some of the underappreciated benefits and/or pain points of your favorite ai tools?'): {'category': 'drafted',
                                                                                                                                                            'source': 'rule '
                                                                                                                                                                      '2.7: '
                                                                                                                                                                      'applicant-only '
                                                                                                                                                                      'fact'},
 ('public-18', 'exercise submission (shared url)'): {'category': 'drafted', 'source': 'rule 2.11: unmatched'},
 ('public-18', 'i agree'): {'category': 'expected', 'members': {'i agree': 'selected'}, 'source': 'rule 2.5: consent'}}
