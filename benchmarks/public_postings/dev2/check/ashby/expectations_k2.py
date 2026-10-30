# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independent second answer key for the DEV-2 check Ashby set, measured as totals only.

This key was decided only from captured question text, synthetic-applicant-v2.json,
the written key rules, and posting locations. It must never be tuned against.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this independently reviewed literal with runtime inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('d2c-a01', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a01', 'about how many employees did that company have?'): {'blank': True,
                                                                  'category': 'expected',
                                                                  'members': {'1,000+': 'unselected',
                                                                              '100 - 250': 'unselected',
                                                                              '250 - 500': 'unselected',
                                                                              '500 - 1,000': 'unselected',
                                                                              'under 100': 'unselected'},
                                                                  'source': 'reviewed: optional field remains empty'},
 ('d2c-a01', "do you have at least 1 year of experience in a people/hr role, or a talent role where you owned or directly supported onboarding. if you don't, please do not apply."): {'category': 'drafted',
                                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                                 'applicant-provided '
                                                                                                                                                                                                 'answer '
                                                                                                                                                                                                 'is '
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
 ('d2c-a01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a01', 'in your most recent role, how many people were on your immediate team, including you?'): {'blank': True,
                                                                                                        'category': 'expected',
                                                                                                        'members': {'11+': 'unselected',
                                                                                                                    '2–3': 'unselected',
                                                                                                                    '4–10': 'unselected',
                                                                                                                    'just me': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'optional '
                                                                                                                  'field '
                                                                                                                  'remains '
                                                                                                                  'empty'},
 ('d2c-a01', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a01', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a01', 'phone number'): {'by_label': {'no - i do not consent to receiving sms text messages': {'answer': 'No - I '
                                                                                                               'do not '
                                                                                                               'consent '
                                                                                                               'to '
                                                                                                               'receiving '
                                                                                                               'SMS '
                                                                                                               'text '
                                                                                                               'messages',
                                                                                                     'category': 'expected',
                                                                                                     'members': {'no - i do not consent to receiving sms text messages': 'selected',
                                                                                                                 'yes - i consent to receiving sms text messages': 'unselected'},
                                                                                                     'source': 'standing '
                                                                                                               'consents: '
                                                                                                               'future '
                                                                                                               'contact '
                                                                                                               'declined'},
                                            'no - i do not consent to receiving whatsapp messages': {'answer': 'No - I '
                                                                                                               'do not '
                                                                                                               'consent '
                                                                                                               'to '
                                                                                                               'receiving '
                                                                                                               'WhatsApp '
                                                                                                               'messages',
                                                                                                     'category': 'expected',
                                                                                                     'members': {'no - i do not consent to receiving whatsapp messages': 'selected',
                                                                                                                 'yes - i consent to receiving whatsapp messages': 'unselected'},
                                                                                                     'source': 'standing '
                                                                                                               'consents: '
                                                                                                               'future '
                                                                                                               'contact '
                                                                                                               'declined'},
                                            'phone number': {'answer': '+14155550139',
                                                             'category': 'expected',
                                                             'source': 'contact.phone'},
                                            'yes - i consent to receiving sms text messages': {'category': 'expected',
                                                                                               'members': {'no - i do not consent to receiving sms text messages': 'unselected',
                                                                                                           'yes - i consent to receiving sms text messages': 'unselected'},
                                                                                               'source': 'standing '
                                                                                                         'consents: '
                                                                                                         'future '
                                                                                                         'contact '
                                                                                                         'declined'},
                                            'yes - i consent to receiving whatsapp messages': {'category': 'expected',
                                                                                               'members': {'no - i do not consent to receiving whatsapp messages': 'unselected',
                                                                                                           'yes - i consent to receiving whatsapp messages': 'unselected'},
                                                                                               'source': 'standing '
                                                                                                         'consents: '
                                                                                                         'future '
                                                                                                         'contact '
                                                                                                         'declined'}},
                               'category': 'drafted',
                               'source': 'reviewed: applicant-provided answer is not settled by a verified fact or '
                                         'unique standing essay'},
 ('d2c-a01', 'pick one recurring process you owned (onboarding, benefits, employee data, etc.). which part were you personally responsible for from start to finish?'): {'category': 'drafted',
                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                   'applicant-provided '
                                                                                                                                                                                   'answer '
                                                                                                                                                                                   'is '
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
 ('d2c-a01', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a01', 'think about a recurring people process you’ve worked on most (e.g., onboarding, benefits, employee data, recruiting ops). which best describes your role in it?'): {'blank': True,
                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                  'members': {'i completed specific steps in a process someone else managed (e.g., sending paperwork, entering data)': 'unselected',
                                                                                                                                                                                              'i designed or launched the process from scratch': 'unselected',
                                                                                                                                                                                              'i haven’t worked on a recurring people process yet': 'unselected',
                                                                                                                                                                                              'i ran the process and made changes to it, like rebuilding a workflow, automating steps, or rewriting documentation': 'unselected',
                                                                                                                                                                                              'i ran the process day to day: i tracked where things stood, followed up with people, and fixed issues as they came up': 'unselected'},
                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                            'optional '
                                                                                                                                                                                            'field '
                                                                                                                                                                                            'remains '
                                                                                                                                                                                            'empty'},
 ('d2c-a01', 'what excites you about the opportunity to join ashby?'): {'category': 'drafted',
                                                                        'source': 'reviewed: applicant-provided answer '
                                                                                  'is not settled by a verified fact '
                                                                                  'or unique standing essay'},
 ('d2c-a01', 'what is your current age?'): {'answer': 'I prefer not to answer',
                                            'category': 'expected',
                                            'decline': True,
                                            'members': {'30-39': 'unselected',
                                                        '40-49': 'unselected',
                                                        '50-59': 'unselected',
                                                        '60 or older': 'unselected',
                                                        'i prefer not to answer': 'selected',
                                                        'under 30': 'unselected'},
                                            'source': 'eeo: decline_to_answer'},
 ('d2c-a01', 'what is your gender identity?'): {'answer': 'I prefer not to answer',
                                                'category': 'expected',
                                                'decline': True,
                                                'members': {'another gender identity': 'unselected',
                                                            'i prefer not to answer': 'selected',
                                                            'man': 'unselected',
                                                            'non-binary': 'unselected',
                                                            'woman': 'unselected'},
                                                'source': 'eeo: decline_to_answer'},
 ('d2c-a01', 'which ashby operating principle do you already practice, and where?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: '
                                                                                                'applicant-provided '
                                                                                                'answer is not settled '
                                                                                                'by a verified fact or '
                                                                                                'unique standing '
                                                                                                'essay'},
 ('d2c-a01', 'which country do you intend to work from?'): {'answer': 'San Francisco',
                                                            'category': 'expected',
                                                            'source': 'contact.city; reviewed location-typeahead '
                                                                      'convention'},
 ('d2c-a01', 'which ethnicity(ies) do you identify with? please select all that apply.'): {'answer': 'I prefer not to '
                                                                                                     'answer',
                                                                                           'category': 'expected',
                                                                                           'decline': True,
                                                                                           'members': {'asian or asian american': 'unselected',
                                                                                                       'black or african american': 'unselected',
                                                                                                       'hispanic or latine': 'unselected',
                                                                                                       'i prefer not to answer': 'selected',
                                                                                                       'indigenous or native american': 'unselected',
                                                                                                       'native hawaiian or other pacific islander': 'unselected',
                                                                                                       'other': 'unselected',
                                                                                                       'white': 'unselected'},
                                                                                           'source': 'eeo: '
                                                                                                     'decline_to_answer'},
 ('d2c-a01', 'which of the following communities do you belong to? please select all that apply.'): {'answer': 'I '
                                                                                                               'prefer '
                                                                                                               'not to '
                                                                                                               'answer',
                                                                                                     'category': 'expected',
                                                                                                     'decline': True,
                                                                                                     'members': {'i prefer not to answer': 'selected',
                                                                                                                 'neurodivergent': 'unselected',
                                                                                                                 'none of the above': 'unselected',
                                                                                                                 'parent': 'unselected',
                                                                                                                 'person with disability': 'unselected',
                                                                                                                 'refugee or immigrant': 'unselected',
                                                                                                                 'veteran': 'unselected'},
                                                                                                     'source': 'eeo: '
                                                                                                               'decline_to_answer'},
 ('d2c-a01', 'will you now or in the future require sponsorship for employment visa status to work in this location?'): {'answer': 'No',
                                                                                                                         'category': 'expected',
                                                                                                                         'source': 'work_authorization '
                                                                                                                                   'and '
                                                                                                                                   'sponsorship; '
                                                                                                                                   'US '
                                                                                                                                   'posting'},
 ('d2c-a02', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a02', 'are you authorized to work in the u.s.?'): {'answer': 'Yes',
                                                          'category': 'expected',
                                                          'members': {'no': 'unselected', 'yes': 'selected'},
                                                          'source': 'work_authorization; US posting'},
 ('d2c-a02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a02', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a02', 'github'): {'answer': 'https://github.com/example-candidate',
                         'category': 'expected',
                         'source': 'links.github'},
 ('d2c-a02', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                           'category': 'expected',
                           'source': 'links.linkedin'},
 ('d2c-a02', 'name pronunciation'): {'blank': True,
                                     'category': 'expected',
                                     'source': 'reviewed: optional field remains empty'},
 ('d2c-a02', 'personal website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('d2c-a02', 'preferred pronouns'): {'blank': True,
                                     'category': 'expected',
                                     'members': {'he/him': 'unselected',
                                                 'she/her': 'unselected',
                                                 'they/them': 'unselected'},
                                     'source': 'reviewed: optional field remains empty'},
 ('d2c-a02', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a02', 'this role requires commuting to our new york or san francisco office three days per week. which location would you be able to work from or relocate to?'): {'answer': 'San '
                                                                                                                                                                                    'Francisco',
                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                          'members': {'i would not be able to work from or relocate to either office location': 'unselected',
                                                                                                                                                                                      'new york': 'unselected',
                                                                                                                                                                                      'san francisco': 'selected'},
                                                                                                                                                                          'source': 'contact.city'},
 ('d2c-a02', 'will you now, or in the future, require sponsorship for an immigration-related employment benefit (e.g., h-1b, o-1, tn, e-3, etc.) to legally work for distyl in the u.s.?'): {'answer': 'No',
                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                             'members': {'no': 'selected',
                                                                                                                                                                                                         'yes': 'unselected'},
                                                                                                                                                                                             'source': 'work_authorization '
                                                                                                                                                                                                       'and '
                                                                                                                                                                                                       'sponsorship; '
                                                                                                                                                                                                       'US '
                                                                                                                                                                                                       'posting'},
 ('d2c-a05', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a05', "if you're not located in nyc, are you willing to relocate?"): {'answer': 'Yes',
                                                                             'category': 'expected',
                                                                             'source': 'relocation.willing'},
 ('d2c-a05', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a05', 'location'): {'answer': 'San Francisco',
                           'category': 'expected',
                           'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a05', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a05', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a05', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a07', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a07', 'do you currently have unrestricted work authorization in the united states?'): {'answer': 'Yes',
                                                                                              'category': 'expected',
                                                                                              'source': 'work_authorization; '
                                                                                                        'US posting'},
 ('d2c-a07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a07', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a07', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a07', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a07', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a07', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a07', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a07', 'this role is based out of our san francisco or new york office and is required to be onsite monday-friday. will you be able to accommodate this?'): {'answer': 'Yes',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'screening.max_in_office_days_per_week '
                                                                                                                                                                             'and '
                                                                                                                                                                             'relocation.willing'},
 ('d2c-a07', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a07', 'why do you want to work at baseten?'): {'answer': 'I want to join Baseten as a Recruiting Coordinator '
                                                                'because the team builds products I use and admire, '
                                                                'and my work at Example Labs shipping reliable Python '
                                                                'services has prepared me to contribute from the first '
                                                                'week.',
                                                      'category': 'expected',
                                                      'source': 'standing:essay_templates.why_company'},
 ('d2c-a07', 'will you now, or in the future, require employment-based visa sponsorship?'): {'answer': 'No',
                                                                                             'category': 'expected',
                                                                                             'source': 'work_authorization '
                                                                                                       'and '
                                                                                                       'sponsorship; '
                                                                                                       'US posting'},
 ('d2c-a09', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a09', 'feel free to share any additional context on your responses above, or anything else you’d like us to know about your experience or interest in this role at langchain.'): {'blank': True,
                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                   'optional '
                                                                                                                                                                                                   'field '
                                                                                                                                                                                                   'remains '
                                                                                                                                                                                                   'empty'},
 ('d2c-a09', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a09', 'have you built ai agents, especially using langchain, langgraph, or similar frameworks?'): {'category': 'drafted',
                                                                                                          'source': 'reviewed: '
                                                                                                                    'applicant-provided '
                                                                                                                    'answer '
                                                                                                                    'is '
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
 ('d2c-a09', 'have you designed agent-based or llm-powered applications?'): {'category': 'drafted',
                                                                             'source': 'reviewed: applicant-provided '
                                                                                       'answer is not settled by a '
                                                                                       'verified fact or unique '
                                                                                       'standing essay'},
 ('d2c-a09', 'have you shipped and operated production software? (not required)'): {'category': 'drafted',
                                                                                    'source': 'reviewed: '
                                                                                              'applicant-provided '
                                                                                              'answer is not settled '
                                                                                              'by a verified fact or '
                                                                                              'unique standing essay'},
 ('d2c-a09', 'how did you hear about this opportunity?'): {'category': 'drafted',
                                                           'source': 'reviewed: applicant-provided answer is not '
                                                                     'settled by a verified fact or unique standing '
                                                                     'essay'},
 ('d2c-a09', 'if applying for bay area or nyc metro role, are you available to work onsite at the corporate office?'): {'answer': 'Yes',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'screening.max_in_office_days_per_week '
                                                                                                                                  'and '
                                                                                                                                  'relocation.willing'},
 ('d2c-a09', 'if referred by a current employee, please share their name here'): {'blank': True,
                                                                                  'category': 'expected',
                                                                                  'source': 'reviewed: optional field '
                                                                                            'remains empty'},
 ('d2c-a09', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a09', "please describe any experience you have working directly with customers. if you're a new/recent grad, feel free to highlight any leadership, teaching, or other people-facing experience from internships or extracurricular activities."): {'category': 'drafted',
                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                     'applicant-provided '
                                                                                                                                                                                                                                                                     'answer '
                                                                                                                                                                                                                                                                     'is '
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
 ('d2c-a09', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a09', 'where are you currently located? (city, state)'): {'answer': 'San Francisco, California',
                                                                 'category': 'expected',
                                                                 'source': 'contact.city and contact.region'},
 ('d2c-a09', 'will you now or in the future require employer sponsorship to obtain or maintain authorization to work in the united states (e.g., h-1b, tn, o-1, etc.)?'): {'answer': 'No',
                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                           'source': 'work_authorization '
                                                                                                                                                                                     'and '
                                                                                                                                                                                     'sponsorship; '
                                                                                                                                                                                     'US '
                                                                                                                                                                                     'posting'},
 ('d2c-a10', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a10', 'feel free to share any additional context on your responses above, or anything else you’d like us to know about your experience or interest in this role at langchain.'): {'blank': True,
                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                                                   'optional '
                                                                                                                                                                                                   'field '
                                                                                                                                                                                                   'remains '
                                                                                                                                                                                                   'empty'},
 ('d2c-a10', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a10', 'have you built ai agents, especially using langchain, langgraph, or similar frameworks?'): {'category': 'drafted',
                                                                                                          'source': 'reviewed: '
                                                                                                                    'applicant-provided '
                                                                                                                    'answer '
                                                                                                                    'is '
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
 ('d2c-a10', 'have you designed agent-based or llm-powered applications?'): {'category': 'drafted',
                                                                             'source': 'reviewed: applicant-provided '
                                                                                       'answer is not settled by a '
                                                                                       'verified fact or unique '
                                                                                       'standing essay'},
 ('d2c-a10', 'have you shipped and operated production software? (not required)'): {'category': 'drafted',
                                                                                    'source': 'reviewed: '
                                                                                              'applicant-provided '
                                                                                              'answer is not settled '
                                                                                              'by a verified fact or '
                                                                                              'unique standing essay'},
 ('d2c-a10', 'how did you hear about this opportunity?'): {'category': 'drafted',
                                                           'source': 'reviewed: applicant-provided answer is not '
                                                                     'settled by a verified fact or unique standing '
                                                                     'essay'},
 ('d2c-a10', 'if applying for bay area or nyc metro role, are you available to work onsite at the corporate office?'): {'answer': 'Yes',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'screening.max_in_office_days_per_week '
                                                                                                                                  'and '
                                                                                                                                  'relocation.willing'},
 ('d2c-a10', 'if referred by a current employee, please share their name here'): {'blank': True,
                                                                                  'category': 'expected',
                                                                                  'source': 'reviewed: optional field '
                                                                                            'remains empty'},
 ('d2c-a10', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a10', "please describe any experience you have working directly with customers. if you're a new/recent grad, feel free to highlight any leadership, teaching, or other people-facing experience from internships or extracurricular activities."): {'category': 'drafted',
                                                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                                                     'applicant-provided '
                                                                                                                                                                                                                                                                     'answer '
                                                                                                                                                                                                                                                                     'is '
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
 ('d2c-a10', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a10', 'where are you currently located? (city, state)'): {'answer': 'San Francisco, California',
                                                                 'category': 'expected',
                                                                 'source': 'contact.city and contact.region'},
 ('d2c-a10', 'will you now or in the future require employer sponsorship to obtain or maintain authorization to work in the united states (e.g., h-1b, tn, o-1, etc.)?'): {'answer': 'No',
                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                           'source': 'work_authorization '
                                                                                                                                                                                     'and '
                                                                                                                                                                                     'sponsorship; '
                                                                                                                                                                                     'US '
                                                                                                                                                                                     'posting'},
 ('d2c-a11', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a11', 'cover letter'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('d2c-a11', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-a11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a11', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a11', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a11', 'location'): {'answer': 'San Francisco',
                           'category': 'expected',
                           'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a11', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a11', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a11', 'why are you interested in working at factory?'): {'answer': 'I want to join Factory as a Recruiting '
                                                                          'Coordinator because the team builds '
                                                                          'products I use and admire, and my work at '
                                                                          'Example Labs shipping reliable Python '
                                                                          'services has prepared me to contribute from '
                                                                          'the first week.',
                                                                'category': 'expected',
                                                                'source': 'standing:essay_templates.why_company'},
 ('d2c-a11', 'willing to come into the office five days a week?'): {'answer': 'Yes',
                                                                    'category': 'expected',
                                                                    'source': 'screening.max_in_office_days_per_week '
                                                                              'and relocation.willing'},
 ('d2c-a12', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a12', 'cover letter'): {'blank': True,
                               'category': 'expected',
                               'source': 'reviewed: optional field remains empty'},
 ('d2c-a12', 'current company'): {'answer': 'Example Labs',
                                  'category': 'expected',
                                  'source': 'experience[0].organization'},
 ('d2c-a12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a12', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a12', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a12', 'location'): {'answer': 'San Francisco',
                           'category': 'expected',
                           'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a12', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a12', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a12', 'why are you interested in working at factory?'): {'answer': 'I want to join Factory as a People Ops '
                                                                          'Coordinator because the team builds '
                                                                          'products I use and admire, and my work at '
                                                                          'Example Labs shipping reliable Python '
                                                                          'services has prepared me to contribute from '
                                                                          'the first week.',
                                                                'category': 'expected',
                                                                'source': 'standing:essay_templates.why_company'},
 ('d2c-a12', 'willing to come into the office five days a week?'): {'answer': 'Yes',
                                                                    'category': 'expected',
                                                                    'source': 'screening.max_in_office_days_per_week '
                                                                              'and relocation.willing'},
 ('d2c-a13', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a13', 'are you able to regularly work from our palo alto hq?'): {'category': 'drafted',
                                                                        'members': {'no': 'unselected',
                                                                                    'yes': 'unselected'},
                                                                        'source': 'reviewed: applicant-provided answer '
                                                                                  'is not settled by a verified fact '
                                                                                  'or unique standing essay'},
 ('d2c-a13', 'do you have any other deadlines or timeline considerations we need to be aware of?'): {'category': 'drafted',
                                                                                                     'source': 'reviewed: '
                                                                                                               'applicant-provided '
                                                                                                               'answer '
                                                                                                               'is not '
                                                                                                               'settled '
                                                                                                               'by a '
                                                                                                               'verified '
                                                                                                               'fact '
                                                                                                               'or '
                                                                                                               'unique '
                                                                                                               'standing '
                                                                                                               'essay'},
 ('d2c-a13', 'do you have authorization to work for any employer in the us?'): {'answer': 'Yes',
                                                                                'category': 'expected',
                                                                                'members': {'no': 'unselected',
                                                                                            'yes': 'selected'},
                                                                                'source': 'work_authorization; US '
                                                                                          'posting'},
 ('d2c-a13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a13', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a13', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a13', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a13', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-a13', 'what excites you about pika?'): {'category': 'drafted',
                                               'source': 'reviewed: applicant-provided answer is not settled by a '
                                                         'verified fact or unique standing essay'},
 ('d2c-a13', 'when is the earliest you would want to start working with us?'): {'category': 'drafted',
                                                                                'source': 'reviewed: '
                                                                                          'applicant-provided answer '
                                                                                          'is not settled by a '
                                                                                          'verified fact or unique '
                                                                                          'standing essay'},
 ('d2c-a13', 'will you now or in the future require sponsorship for employment in the united states?'): {'answer': 'No',
                                                                                                         'category': 'expected',
                                                                                                         'members': {'no': 'selected',
                                                                                                                     'yes': 'unselected'},
                                                                                                         'source': 'work_authorization '
                                                                                                                   'and '
                                                                                                                   'sponsorship; '
                                                                                                                   'US '
                                                                                                                   'posting'},
 ('d2c-a14', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a14', 'additional information or a note you want to share'): {'blank': True,
                                                                     'category': 'expected',
                                                                     'source': 'reviewed: optional field remains '
                                                                               'empty'},
 ('d2c-a14', 'do you currently work for crusoe, or have you worked for crusoe in the past?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'experience[0].organization'},
 ('d2c-a14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a14', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a14', 'github/portfolio/twitter/etc'): {'answer': 'https://github.com/example-candidate',
                                               'category': 'expected',
                                               'source': 'links.github'},
 ('d2c-a14', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a14', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a14', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'answer': 'No - I do '
                                                                                                           'not '
                                                                                                           'consent to '
                                                                                                           'receiving '
                                                                                                           'text '
                                                                                                           'messages',
                                                                                                 'category': 'expected',
                                                                                                 'members': {'no - i do not consent to receiving text messages': 'selected',
                                                                                                             'yes - i consent to receiving text messages': 'unselected'},
                                                                                                 'source': 'standing '
                                                                                                           'consents: '
                                                                                                           'future '
                                                                                                           'contact '
                                                                                                           'declined'},
                                            'phone number': {'answer': '+14155550139',
                                                             'category': 'expected',
                                                             'source': 'contact.phone'},
                                            'yes - i consent to receiving text messages': {'category': 'expected',
                                                                                           'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                       'yes - i consent to receiving text messages': 'unselected'},
                                                                                           'source': 'standing '
                                                                                                     'consents: future '
                                                                                                     'contact '
                                                                                                     'declined'}},
                               'category': 'drafted',
                               'source': 'reviewed: applicant-provided answer is not settled by a verified fact or '
                                         'unique standing essay'},
 ('d2c-a14', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a14', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a14', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a14', 'which state, province, or region do you currently live in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('d2c-a14', 'will you now or in the future require immigration sponsorship to work for crusoe?'): {'answer': 'No',
                                                                                                    'category': 'expected',
                                                                                                    'source': 'work_authorization '
                                                                                                              'and '
                                                                                                              'sponsorship; '
                                                                                                              'US '
                                                                                                              'posting'},
 ('d2c-a15', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a15', 'additional information or a note you want to share'): {'blank': True,
                                                                     'category': 'expected',
                                                                     'source': 'reviewed: optional field remains '
                                                                               'empty'},
 ('d2c-a15', 'do you currently work for crusoe, or have you worked for crusoe in the past?'): {'answer': 'No',
                                                                                               'category': 'expected',
                                                                                               'source': 'experience[0].organization'},
 ('d2c-a15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a15', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a15', 'github/portfolio/twitter/etc'): {'answer': 'https://github.com/example-candidate',
                                               'category': 'expected',
                                               'source': 'links.github'},
 ('d2c-a15', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a15', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a15', 'phone number'): {'by_label': {'no - i do not consent to receiving text messages': {'answer': 'No - I do '
                                                                                                           'not '
                                                                                                           'consent to '
                                                                                                           'receiving '
                                                                                                           'text '
                                                                                                           'messages',
                                                                                                 'category': 'expected',
                                                                                                 'members': {'no - i do not consent to receiving text messages': 'selected',
                                                                                                             'yes - i consent to receiving text messages': 'unselected'},
                                                                                                 'source': 'standing '
                                                                                                           'consents: '
                                                                                                           'future '
                                                                                                           'contact '
                                                                                                           'declined'},
                                            'phone number': {'answer': '+14155550139',
                                                             'category': 'expected',
                                                             'source': 'contact.phone'},
                                            'yes - i consent to receiving text messages': {'category': 'expected',
                                                                                           'members': {'no - i do not consent to receiving text messages': 'unselected',
                                                                                                       'yes - i consent to receiving text messages': 'unselected'},
                                                                                           'source': 'standing '
                                                                                                     'consents: future '
                                                                                                     'contact '
                                                                                                     'declined'}},
                               'category': 'drafted',
                               'source': 'reviewed: applicant-provided answer is not settled by a verified fact or '
                                         'unique standing essay'},
 ('d2c-a15', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a15', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a15', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a15', 'which state, province, or region do you currently live in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('d2c-a15', 'will you now or in the future require immigration sponsorship to work for crusoe?'): {'answer': 'No',
                                                                                                    'category': 'expected',
                                                                                                    'source': 'work_authorization '
                                                                                                              'and '
                                                                                                              'sponsorship; '
                                                                                                              'US '
                                                                                                              'posting'},
 ('d2c-a16', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a16', 'are you able and willing to work onsite at our san francisco/san jose office 4 days a week?'): {'answer': 'Yes',
                                                                                                              'category': 'expected',
                                                                                                              'source': 'screening.max_in_office_days_per_week '
                                                                                                                        'and '
                                                                                                                        'relocation.willing'},
 ('d2c-a16', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'work_authorization; US posting'},
 ('d2c-a16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a16', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a16', 'have you built a data center development project finance model?'): {'category': 'drafted',
                                                                                  'source': 'reviewed: '
                                                                                            'applicant-provided answer '
                                                                                            'is not settled by a '
                                                                                            'verified fact or unique '
                                                                                            'standing essay'},
 ('d2c-a16', 'have you completed a data center acquisition?'): {'category': 'drafted',
                                                                'source': 'reviewed: applicant-provided answer is not '
                                                                          'settled by a verified fact or unique '
                                                                          'standing essay'},
 ('d2c-a16', 'have you raised capital for a data center development project before?'): {'category': 'drafted',
                                                                                        'source': 'reviewed: '
                                                                                                  'applicant-provided '
                                                                                                  'answer is not '
                                                                                                  'settled by a '
                                                                                                  'verified fact or '
                                                                                                  'unique standing '
                                                                                                  'essay'},
 ('d2c-a16', 'interview recording consent'): {'answer': 'Opt out of recording',
                                              'category': 'expected',
                                              'members': {'opt out of recording': 'selected',
                                                          'yes, i consent to be recorded': 'unselected'},
                                              'source': 'standing.consents.recording_consent'},
 ('d2c-a16', 'lambda may agree to sponsor individuals to obtain work authorization (such as h-1b, tn or o-1 visa status). will you now or in the future require sponsorship from lambda to maintain your work authorization in the u.s.?'): {'answer': 'No',
                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                             'source': 'work_authorization '
                                                                                                                                                                                                                                                       'and '
                                                                                                                                                                                                                                                       'sponsorship; '
                                                                                                                                                                                                                                                       'US '
                                                                                                                                                                                                                                                       'posting'},
 ('d2c-a16', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a16', 'location'): {'answer': 'San Francisco',
                           'category': 'expected',
                           'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a16', 'most recent company'): {'answer': 'Example Labs',
                                      'category': 'expected',
                                      'source': 'experience[0].organization'},
 ('d2c-a16', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a16', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a16', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a16', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a16', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a17', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a17', 'are you able and willing to work onsite at our san francisco or san jose office 4 days a week?'): {'answer': 'Yes',
                                                                                                                 'category': 'expected',
                                                                                                                 'source': 'screening.max_in_office_days_per_week '
                                                                                                                           'and '
                                                                                                                           'relocation.willing'},
 ('d2c-a17', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'work_authorization; US posting'},
 ('d2c-a17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a17', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a17', 'interview recording consent'): {'answer': 'Opt out of recording',
                                              'category': 'expected',
                                              'members': {'opt out of recording': 'selected',
                                                          'yes, i consent to be recorded': 'unselected'},
                                              'source': 'standing.consents.recording_consent'},
 ('d2c-a17', 'lambda may agree to sponsor individuals to obtain work authorization (such as h-1b, tn or o-1 visa status). will you now or in the future require sponsorship from lambda to maintain your work authorization in the u.s.?'): {'answer': 'No',
                                                                                                                                                                                                                                             'category': 'expected',
                                                                                                                                                                                                                                             'source': 'work_authorization '
                                                                                                                                                                                                                                                       'and '
                                                                                                                                                                                                                                                       'sponsorship; '
                                                                                                                                                                                                                                                       'US '
                                                                                                                                                                                                                                                       'posting'},
 ('d2c-a17', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a17', 'location'): {'answer': 'San Francisco',
                           'category': 'expected',
                           'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a17', 'most recent company'): {'answer': 'Example Labs',
                                      'category': 'expected',
                                      'source': 'experience[0].organization'},
 ('d2c-a17', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a17', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a17', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a17', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a17', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a18', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a18', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'work_authorization; US posting'},
 ('d2c-a18', 'are you located in san francisco or nyc, and/or willing to relocate?'): {'answer': 'Yes',
                                                                                       'category': 'expected',
                                                                                       'source': 'contact.city and '
                                                                                                 'relocation.willing'},
 ('d2c-a18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a18', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a18', 'mercor follows an on-site work culture. are you willing to work in the office monday-friday?'): {'answer': 'Yes',
                                                                                                               'category': 'expected',
                                                                                                               'source': 'screening.max_in_office_days_per_week '
                                                                                                                         'and '
                                                                                                                         'relocation.willing'},
 ('d2c-a18', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a18', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a18', 'what is your earliest potential start date?'): {'category': 'drafted',
                                                              'source': 'reviewed: applicant-provided answer is not '
                                                                        'settled by a verified fact or unique standing '
                                                                        'essay'},
 ('d2c-a18', 'where are you currently located?'): {'answer': 'San Francisco',
                                                   'category': 'expected',
                                                   'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a18', 'which office are you applying to? (select both if appropriate)'): {'answer': 'San Francisco HQ - 181 '
                                                                                           'Fremont Street',
                                                                                 'category': 'expected',
                                                                                 'members': {'new york city - 1 world trade': 'unselected',
                                                                                             'san francisco hq - 181 fremont street': 'selected'},
                                                                                 'source': 'contact.city'},
 ('d2c-a18', 'will you require work sponsorship now and/or in the future?'): {'answer': 'No',
                                                                              'category': 'expected',
                                                                              'source': 'work_authorization and '
                                                                                        'sponsorship; US posting'},
 ('d2c-a19', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a19', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                           'category': 'expected',
                                                                           'source': 'work_authorization; US posting'},
 ('d2c-a19', 'are you located in san francisco or nyc, and/or willing to relocate?'): {'answer': 'Yes',
                                                                                       'category': 'expected',
                                                                                       'source': 'contact.city and '
                                                                                                 'relocation.willing'},
 ('d2c-a19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a19', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'links.linkedin'},
 ('d2c-a19', 'mercor follows an on-site work culture. are you willing to work in the office monday-friday?'): {'answer': 'Yes',
                                                                                                               'category': 'expected',
                                                                                                               'source': 'screening.max_in_office_days_per_week '
                                                                                                                         'and '
                                                                                                                         'relocation.willing'},
 ('d2c-a19', 'name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a19', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a19', 'what is your earliest potential start date?'): {'category': 'drafted',
                                                              'source': 'reviewed: applicant-provided answer is not '
                                                                        'settled by a verified fact or unique standing '
                                                                        'essay'},
 ('d2c-a19', 'where are you currently located?'): {'answer': 'San Francisco',
                                                   'category': 'expected',
                                                   'source': 'contact.city; reviewed location-typeahead convention'},
 ('d2c-a19', 'which office are you applying to? (select both if appropriate)'): {'answer': 'San Francisco HQ - 181 '
                                                                                           'Fremont Street',
                                                                                 'category': 'expected',
                                                                                 'members': {'new york city - 1 world trade': 'unselected',
                                                                                             'san francisco hq - 181 fremont street': 'selected'},
                                                                                 'source': 'contact.city'},
 ('d2c-a19', 'will you require work sponsorship now and/or in the future?'): {'answer': 'No',
                                                                              'category': 'expected',
                                                                              'source': 'work_authorization and '
                                                                                        'sponsorship; US posting'},
 ('d2c-a20', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a20', 'are you authorized to work for any employer in the united states of america?'): {'answer': 'Yes',
                                                                                               'category': 'expected',
                                                                                               'source': 'work_authorization; '
                                                                                                         'US posting'},
 ('d2c-a20', 'do you identify as transgender?'): {'answer': 'I prefer not to answer',
                                                  'category': 'expected',
                                                  'decline': True,
                                                  'members': {'i prefer not to answer': 'selected',
                                                              'no': 'unselected',
                                                              'yes': 'unselected'},
                                                  'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'do you now, or will you at any point in the future, require sponsorship?'): {'answer': 'No',
                                                                                           'category': 'expected',
                                                                                           'source': 'work_authorization '
                                                                                                     'and sponsorship; '
                                                                                                     'US posting'},
 ('d2c-a20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a20', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a20', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'how do you identify your sexual orientation? please select all that apply.'): {'answer': 'I prefer not '
                                                                                                       'to answer',
                                                                                             'category': 'expected',
                                                                                             'decline': True,
                                                                                             'members': {'bisexual': 'unselected',
                                                                                                         'gay': 'unselected',
                                                                                                         'heterosexual / straight': 'unselected',
                                                                                                         'i prefer not to answer': 'selected',
                                                                                                         'lesbian': 'unselected',
                                                                                                         'other': 'unselected',
                                                                                                         'queer': 'unselected'},
                                                                                             'source': 'eeo: '
                                                                                                       'decline_to_answer'},
 ('d2c-a20', 'if you were referred to this role by a valon employee, please write their name below.'): {'blank': True,
                                                                                                        'category': 'expected',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'optional '
                                                                                                                  'field '
                                                                                                                  'remains '
                                                                                                                  'empty'},
 ('d2c-a20', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a20', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a20', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a20', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-a20', 'what is your current age?'): {'answer': 'I prefer not to answer',
                                            'category': 'expected',
                                            'decline': True,
                                            'members': {'30-39': 'unselected',
                                                        '40-49': 'unselected',
                                                        '50-59': 'unselected',
                                                        '60 or older': 'unselected',
                                                        'i prefer not to answer': 'selected',
                                                        'under 30': 'unselected'},
                                            'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'what is your gender identity?'): {'answer': 'I prefer not to answer',
                                                'category': 'expected',
                                                'decline': True,
                                                'members': {'another gender identity': 'unselected',
                                                            'i prefer not to answer': 'selected',
                                                            'man': 'unselected',
                                                            'non-binary': 'unselected',
                                                            'woman': 'unselected'},
                                                'source': 'eeo: decline_to_answer'},
 ('d2c-a20', 'which ethnicity(ies) do you identify with? please select all that apply.'): {'answer': 'I prefer not to '
                                                                                                     'answer',
                                                                                           'category': 'expected',
                                                                                           'decline': True,
                                                                                           'members': {'asian or asian american': 'unselected',
                                                                                                       'black or african american': 'unselected',
                                                                                                       'hispanic or latine': 'unselected',
                                                                                                       'i prefer not to answer': 'selected',
                                                                                                       'indigenous or native american': 'unselected',
                                                                                                       'native hawaiian or other pacific islander': 'unselected',
                                                                                                       'other': 'unselected',
                                                                                                       'white': 'unselected'},
                                                                                           'source': 'eeo: '
                                                                                                     'decline_to_answer'},
 ('d2c-a20', 'which of the following communities do you belong to? please select all that apply.'): {'answer': 'I '
                                                                                                               'prefer '
                                                                                                               'not to '
                                                                                                               'answer',
                                                                                                     'category': 'expected',
                                                                                                     'decline': True,
                                                                                                     'members': {'i prefer not to answer': 'selected',
                                                                                                                 'neurodiverse': 'unselected',
                                                                                                                 'none of the above': 'unselected',
                                                                                                                 'parent': 'unselected',
                                                                                                                 'person with disability': 'unselected',
                                                                                                                 'refugee or immigrant': 'unselected',
                                                                                                                 'veteran': 'unselected'},
                                                                                                     'source': 'eeo: '
                                                                                                               'decline_to_answer'},
 ('d2c-a21', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('d2c-a21', 'are you authorized to work for any employer in the united states of america?'): {'answer': 'Yes',
                                                                                               'category': 'expected',
                                                                                               'source': 'work_authorization; '
                                                                                                         'US posting'},
 ('d2c-a21', 'do you identify as transgender?'): {'answer': 'I prefer not to answer',
                                                  'category': 'expected',
                                                  'decline': True,
                                                  'members': {'i prefer not to answer': 'selected',
                                                              'no': 'unselected',
                                                              'yes': 'unselected'},
                                                  'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'do you now, or will you at any point in the future, require sponsorship?'): {'answer': 'No',
                                                                                           'category': 'expected',
                                                                                           'source': 'work_authorization '
                                                                                                     'and sponsorship; '
                                                                                                     'US posting'},
 ('d2c-a21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('d2c-a21', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('d2c-a21', 'gender'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'members': {'decline to self-identify': 'selected',
                                     'female': 'unselected',
                                     'male': 'unselected'},
                         'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'how do you identify your sexual orientation? please select all that apply.'): {'answer': 'I prefer not '
                                                                                                       'to answer',
                                                                                             'category': 'expected',
                                                                                             'decline': True,
                                                                                             'members': {'bisexual': 'unselected',
                                                                                                         'gay': 'unselected',
                                                                                                         'heterosexual / straight': 'unselected',
                                                                                                         'i prefer not to answer': 'selected',
                                                                                                         'lesbian': 'unselected',
                                                                                                         'other': 'unselected',
                                                                                                         'queer': 'unselected'},
                                                                                             'source': 'eeo: '
                                                                                                       'decline_to_answer'},
 ('d2c-a21', 'if you were referred to this role by a valon employee, please write their name below.'): {'blank': True,
                                                                                                        'category': 'expected',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'optional '
                                                                                                                  'field '
                                                                                                                  'remains '
                                                                                                                  'empty'},
 ('d2c-a21', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                   'category': 'expected',
                                   'source': 'links.linkedin'},
 ('d2c-a21', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('d2c-a21', 'race'): {'answer': 'Decline to self-identify',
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
                       'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'resume'): {'answer': 'morgan-example-resume.pdf',
                         'category': 'expected',
                         'source': 'profile:synthetic resume'},
 ('d2c-a21', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                 'category': 'expected',
                                 'decline': True,
                                 'members': {'i am not a protected veteran': 'unselected',
                                             'i decline to self-identify for protected veteran status': 'selected',
                                             'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                 'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('d2c-a21', 'what is your current age?'): {'answer': 'I prefer not to answer',
                                            'category': 'expected',
                                            'decline': True,
                                            'members': {'30-39': 'unselected',
                                                        '40-49': 'unselected',
                                                        '50-59': 'unselected',
                                                        '60 or older': 'unselected',
                                                        'i prefer not to answer': 'selected',
                                                        'under 30': 'unselected'},
                                            'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'what is your gender identity?'): {'answer': 'I prefer not to answer',
                                                'category': 'expected',
                                                'decline': True,
                                                'members': {'another gender identity': 'unselected',
                                                            'i prefer not to answer': 'selected',
                                                            'man': 'unselected',
                                                            'non-binary': 'unselected',
                                                            'woman': 'unselected'},
                                                'source': 'eeo: decline_to_answer'},
 ('d2c-a21', 'which ethnicity(ies) do you identify with? please select all that apply.'): {'answer': 'I prefer not to '
                                                                                                     'answer',
                                                                                           'category': 'expected',
                                                                                           'decline': True,
                                                                                           'members': {'asian or asian american': 'unselected',
                                                                                                       'black or african american': 'unselected',
                                                                                                       'hispanic or latine': 'unselected',
                                                                                                       'i prefer not to answer': 'selected',
                                                                                                       'indigenous or native american': 'unselected',
                                                                                                       'native hawaiian or other pacific islander': 'unselected',
                                                                                                       'other': 'unselected',
                                                                                                       'white': 'unselected'},
                                                                                           'source': 'eeo: '
                                                                                                     'decline_to_answer'},
 ('d2c-a21', 'which of the following communities do you belong to? please select all that apply.'): {'answer': 'I '
                                                                                                               'prefer '
                                                                                                               'not to '
                                                                                                               'answer',
                                                                                                     'category': 'expected',
                                                                                                     'decline': True,
                                                                                                     'members': {'i prefer not to answer': 'selected',
                                                                                                                 'neurodiverse': 'unselected',
                                                                                                                 'none of the above': 'unselected',
                                                                                                                 'parent': 'unselected',
                                                                                                                 'person with disability': 'unselected',
                                                                                                                 'refugee or immigrant': 'unselected',
                                                                                                                 'veteran': 'unselected'},
                                                                                                     'source': 'eeo: '
                                                                                                               'decline_to_answer'}}
