# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""SEALED benchmark expectations.

This set is independently keyed from read-only captures and the synthetic profile.
It must never be used to tune ApplyPilot.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this sealed literal with runtime inference or tune against it.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('sealed-01', 'are you a veteran, active member or reservist of the united states armed forces?'): {'answer': 'I '
                                                                                                               "don't "
                                                                                                               'wish '
                                                                                                               'to '
                                                                                                               'answer',
                                                                                                     'category': 'expected',
                                                                                                     'decline': True,
                                                                                                     'source': 'reviewed: '
                                                                                                               'captured '
                                                                                                               'options '
                                                                                                               'and '
                                                                                                               'synthetic '
                                                                                                               'profile'},
 ('sealed-01', 'are you legally authorized to work in the us?'): {'answer': 'Yes',
                                                                  'category': 'expected',
                                                                  'source': 'reviewed: captured options and synthetic '
                                                                            'profile'},
 ('sealed-01', 'at the time of application, are you 18+ years of age?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured options and '
                                                                                    'synthetic profile'},
 ('sealed-01', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-01', 'degree'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-01', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, other) that substantially limits 1 or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning?'): {'answer': 'I '
                                                                                                                                                                                                                                                                                              "don't "
                                                                                                                                                                                                                                                                                              'wish '
                                                                                                                                                                                                                                                                                              'to '
                                                                                                                                                                                                                                                                                              'answer',
                                                                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                                                                    'decline': True,
                                                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                                                                                              'options '
                                                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                                                                                              'profile'},
 ('sealed-01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-01', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-01', 'have you ever worked for or provided services to roblox, inc. or any of its subsidiaries as a full-time employee, part-time employee, contractor, intern, or agency worker?'): {'category': 'drafted',
                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                          'no '
                                                                                                                                                                                                          'verified '
                                                                                                                                                                                                          'fact '
                                                                                                                                                                                                          'settles '
                                                                                                                                                                                                          'this '
                                                                                                                                                                                                          'selection'},
 ('sealed-01', 'how did you first hear about this role?'): {'answer': 'LinkedIn',
                                                            'category': 'expected',
                                                            'source': 'reviewed: captured options and synthetic '
                                                                      'profile'},
 ('sealed-01', 'how would you describe your gender identity?'): {'answer': "I don't wish to answer",
                                                                 'category': 'expected',
                                                                 'decline': True,
                                                                 'source': 'reviewed: captured options and synthetic '
                                                                           'profile'},
 ('sealed-01', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't "
                                                                                                          'wish to '
                                                                                                          'answer',
                                                                                                'category': 'expected',
                                                                                                'decline': True,
                                                                                                'source': 'reviewed: '
                                                                                                          'captured '
                                                                                                          'options and '
                                                                                                          'synthetic '
                                                                                                          'profile'},
 ('sealed-01', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-01', 'legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-01', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-01', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-01', "please review and acknowledge roblox's candidate arbitration agreement"): {'answer': 'I acknowledge '
                                                                                                     'that I received '
                                                                                                     'and had the '
                                                                                                     'opportunity to '
                                                                                                     "review Roblox's "
                                                                                                     'Candidate '
                                                                                                     'Arbitration '
                                                                                                     'Agreement, and I '
                                                                                                     'agree to be '
                                                                                                     'bound by its '
                                                                                                     'terms.',
                                                                                           'category': 'expected',
                                                                                           'source': 'reviewed: '
                                                                                                     'captured options '
                                                                                                     'and synthetic '
                                                                                                     'profile'},
 ('sealed-01', "please review and acknowledge roblox's job applicant privacy notice"): {'answer': 'I acknowledge that '
                                                                                                  'I have read and '
                                                                                                  "understood Roblox's "
                                                                                                  'Job Applicant '
                                                                                                  'Privacy Notice.',
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: captured '
                                                                                                  'options and '
                                                                                                  'synthetic profile'},
 ('sealed-01', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-01', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-01', 'roblox username'): {'blank': True,
                                    'category': 'expected',
                                    'source': 'reviewed: optional field remains empty'},
 ('sealed-01', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-01', 'when will you be available to work as a full-time, permanent employee? full-time means working 40 hours per week while being based in our san mateo, ca headquarters.'): {'category': 'drafted',
                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                    'no '
                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                    'settles '
                                                                                                                                                                                                    'this '
                                                                                                                                                                                                    'selection'},
 ('sealed-01', 'will you now or in the future require sponsorship for work authorization?'): {'answer': 'No',
                                                                                              'category': 'expected',
                                                                                              'source': 'review: US '
                                                                                                        'citizen, US '
                                                                                                        'job: no '
                                                                                                        'sponsorship'},
 ('sealed-02', 'are you a veteran, active member or reservist of the united states armed forces?'): {'answer': 'I '
                                                                                                               "don't "
                                                                                                               'wish '
                                                                                                               'to '
                                                                                                               'answer',
                                                                                                     'category': 'expected',
                                                                                                     'decline': True,
                                                                                                     'source': 'reviewed: '
                                                                                                               'captured '
                                                                                                               'options '
                                                                                                               'and '
                                                                                                               'synthetic '
                                                                                                               'profile'},
 ('sealed-02', 'are you legally authorized to work in the us?'): {'answer': 'Yes',
                                                                  'category': 'expected',
                                                                  'source': 'reviewed: captured options and synthetic '
                                                                            'profile'},
 ('sealed-02', 'at the time of application, are you 18+ years of age?'): {'answer': 'Yes',
                                                                          'category': 'expected',
                                                                          'source': 'reviewed: captured options and '
                                                                                    'synthetic profile'},
 ('sealed-02', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-02', 'degree'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-02', 'do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, other) that substantially limits 1 or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning?'): {'answer': 'I '
                                                                                                                                                                                                                                                                                              "don't "
                                                                                                                                                                                                                                                                                              'wish '
                                                                                                                                                                                                                                                                                              'to '
                                                                                                                                                                                                                                                                                              'answer',
                                                                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                                                                    'decline': True,
                                                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                                                                                              'options '
                                                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                                                                                              'profile'},
 ('sealed-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-02', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-02', 'have you ever worked for or provided services to roblox, inc. or any of its subsidiaries as a full-time employee, part-time employee, contractor, intern, or agency worker?'): {'category': 'drafted',
                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                          'no '
                                                                                                                                                                                                          'verified '
                                                                                                                                                                                                          'fact '
                                                                                                                                                                                                          'settles '
                                                                                                                                                                                                          'this '
                                                                                                                                                                                                          'selection'},
 ('sealed-02', 'how did you first hear about this role?'): {'answer': 'LinkedIn',
                                                            'category': 'expected',
                                                            'source': 'reviewed: captured options and synthetic '
                                                                      'profile'},
 ('sealed-02', 'how would you describe your gender identity?'): {'answer': "I don't wish to answer",
                                                                 'category': 'expected',
                                                                 'decline': True,
                                                                 'source': 'reviewed: captured options and synthetic '
                                                                           'profile'},
 ('sealed-02', 'how would you describe your racial/ethnic background? (mark all that apply)'): {'answer': "I don't "
                                                                                                          'wish to '
                                                                                                          'answer',
                                                                                                'category': 'expected',
                                                                                                'decline': True,
                                                                                                'source': 'reviewed: '
                                                                                                          'captured '
                                                                                                          'options and '
                                                                                                          'synthetic '
                                                                                                          'profile'},
 ('sealed-02', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-02', 'legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-02', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-02', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-02', "please review and acknowledge roblox's candidate arbitration agreement"): {'answer': 'I acknowledge '
                                                                                                     'that I received '
                                                                                                     'and had the '
                                                                                                     'opportunity to '
                                                                                                     "review Roblox's "
                                                                                                     'Candidate '
                                                                                                     'Arbitration '
                                                                                                     'Agreement, and I '
                                                                                                     'agree to be '
                                                                                                     'bound by its '
                                                                                                     'terms.',
                                                                                           'category': 'expected',
                                                                                           'source': 'reviewed: '
                                                                                                     'captured options '
                                                                                                     'and synthetic '
                                                                                                     'profile'},
 ('sealed-02', "please review and acknowledge roblox's job applicant privacy notice"): {'answer': 'I acknowledge that '
                                                                                                  'I have read and '
                                                                                                  "understood Roblox's "
                                                                                                  'Job Applicant '
                                                                                                  'Privacy Notice.',
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: captured '
                                                                                                  'options and '
                                                                                                  'synthetic profile'},
 ('sealed-02', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-02', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-02', 'roblox occupies a rare position: it is simultaneously a gaming platform, a social network, a creation engine, and a user generated- content marketplace. our product serves audiences from age 5 to 25+ and over 130 million daily active users. that breadth creates both opportunity and meaningful product complexity. identify a roblox feature that you believe would be beneficial for roblox to build and why?'): {'category': 'drafted',
                                                                                                                                                                                                                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'no '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'unique '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'standing '
                                                                                                                                                                                                                                                                                                                                                                                                                                                    'essay'},
 ('sealed-02', 'roblox username'): {'blank': True,
                                    'category': 'expected',
                                    'source': 'reviewed: optional field remains empty'},
 ('sealed-02', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-02', 'when will you be available to work as a full-time, permanent employee? full-time means working 40 hours per week while being based in our san mateo, ca headquarters.'): {'category': 'drafted',
                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                    'no '
                                                                                                                                                                                                    'verified '
                                                                                                                                                                                                    'fact '
                                                                                                                                                                                                    'settles '
                                                                                                                                                                                                    'this '
                                                                                                                                                                                                    'selection'},
 ('sealed-02', 'will you now or in the future require sponsorship for work authorization?'): {'answer': 'No',
                                                                                              'category': 'expected',
                                                                                              'source': 'review: US '
                                                                                                        'citizen, US '
                                                                                                        'job: no '
                                                                                                        'sponsorship'},
 ('sealed-03', 'are you a close relative of a government official (i.e., child/step-child, spouse/partner, parent/guardian, aunt/uncle, first cousin, in-law)?'): {'answer': 'No, '
                                                                                                                                                                             'I '
                                                                                                                                                                             'am '
                                                                                                                                                                             'not '
                                                                                                                                                                             'a '
                                                                                                                                                                             'relative '
                                                                                                                                                                             'of '
                                                                                                                                                                             'a '
                                                                                                                                                                             'government '
                                                                                                                                                                             'official.',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'profile'},
 ('sealed-03', 'are you a current government official or were you a government official in the last five years (e.g., employee of a government agency or a government owned/controlled company, holder of public office or a civil service position)?'): {'answer': 'No, '
                                                                                                                                                                                                                                                                    'I '
                                                                                                                                                                                                                                                                    'am '
                                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                                    'current '
                                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                                    'former '
                                                                                                                                                                                                                                                                    'Government '
                                                                                                                                                                                                                                                                    'Official',
                                                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                                                                    'options '
                                                                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                                                                    'profile'},
 ('sealed-03', 'are you at least 18 years of age?'): {'answer': 'Yes',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                             'category': 'expected',
                                             'decline': True,
                                             'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'are you legally authorized to work in the country where this position is located?'): {'answer': 'Yes',
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'options '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'profile'},
 ('sealed-03', 'company name'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('sealed-03', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-03', 'current role'): {'answer': 'Current role',
                                 'category': 'expected',
                                 'members': {'current role': 'selected'},
                                 'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'degree'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-03', 'discipline'): {'answer': 'Computer Science',
                               'category': 'expected',
                               'source': 'education[0].field_of_study'},
 ('sealed-03', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-03', 'end date month'): {'category': 'drafted',
                                   'source': 'reviewed: no verified fact settles this selection'},
 ('sealed-03', 'end date year'): {'category': 'drafted',
                                  'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-03', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-03', 'gender'): {'answer': 'Decline To Self Identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'have you previously been employed by coinbase in any capacity?'): {'answer': 'No',
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: captured '
                                                                                             'options and synthetic '
                                                                                             'profile'},
 ('sealed-03', 'how did you hear about this job?'): {'answer': 'LinkedIn',
                                                     'category': 'expected',
                                                     'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'i am available to begin a potential full-time role before september 2028.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: no '
                                                                                                        'verified fact '
                                                                                                        'settles this '
                                                                                                        'selection'},
 ('sealed-03', 'i understand that coinbase may use ai tools to assist in the application and interview process.'): {'answer': 'Yes',
                                                                                                                    'category': 'expected',
                                                                                                                    'source': 'reviewed: '
                                                                                                                              'captured '
                                                                                                                              'options '
                                                                                                                              'and '
                                                                                                                              'synthetic '
                                                                                                                              'profile'},
 ('sealed-03', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-03', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                         'category': 'expected',
                                         'source': 'links.linkedin'},
 ('sealed-03', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-03', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-03', 'please confirm receipt of the above linked global data privacy notice and us arbitration agreement.'): {'answer': 'Confirmed',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'profile'},
 ('sealed-03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-03', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-03', 'start date month'): {'answer': 'January',
                                     'category': 'expected',
                                     'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('sealed-03', 'title'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-03', 'to your knowledge, do you or a close relative currently hold a role, have a significant financial interest in, or maintain a close personal relationship with a senior leader at a company connected to coinbase that could create an actual or perceived conflict of interest?'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                                                                                                              'options '
                                                                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                                                                                                              'profile'},
 ('sealed-03', 'to your knowledge, were you referred to this position by a senior leader or decision‑maker at a current or prospective institutional client, business partner, or vendor of coinbase?'): {'answer': 'No',
                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                    'options '
                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                    'profile'},
 ('sealed-03', 'veteran status'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-03', 'which best describes your hands-on experience with sql and python for data work?'): {'category': 'drafted',
                                                                                                     'source': 'reviewed: '
                                                                                                               'no '
                                                                                                               'verified '
                                                                                                               'fact '
                                                                                                               'settles '
                                                                                                               'this '
                                                                                                               'selection'},
 ('sealed-03', 'which of the following best describes how you use ai tools today?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: no verified '
                                                                                                'fact settles this '
                                                                                                'selection'},
 ('sealed-03', 'will you require sponsorship for employment visa status now or in the future?'): {'answer': 'No',
                                                                                                  'category': 'expected',
                                                                                                  'source': 'reviewed: '
                                                                                                            'captured '
                                                                                                            'options '
                                                                                                            'and '
                                                                                                            'synthetic '
                                                                                                            'profile'},
 ('sealed-04', 'are you a close relative of a government official (i.e., child/step-child, spouse/partner, parent/guardian, aunt/uncle, first cousin, in-law)?'): {'answer': 'No, '
                                                                                                                                                                             'I '
                                                                                                                                                                             'am '
                                                                                                                                                                             'not '
                                                                                                                                                                             'a '
                                                                                                                                                                             'relative '
                                                                                                                                                                             'of '
                                                                                                                                                                             'a '
                                                                                                                                                                             'government '
                                                                                                                                                                             'official.',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                             'captured '
                                                                                                                                                                             'options '
                                                                                                                                                                             'and '
                                                                                                                                                                             'synthetic '
                                                                                                                                                                             'profile'},
 ('sealed-04', 'are you a current government official or were you a government official in the last five years (e.g., employee of a government agency or a government owned/controlled company, holder of public office or a civil service position)?'): {'answer': 'No, '
                                                                                                                                                                                                                                                                    'I '
                                                                                                                                                                                                                                                                    'am '
                                                                                                                                                                                                                                                                    'not '
                                                                                                                                                                                                                                                                    'a '
                                                                                                                                                                                                                                                                    'current '
                                                                                                                                                                                                                                                                    'or '
                                                                                                                                                                                                                                                                    'former '
                                                                                                                                                                                                                                                                    'Government '
                                                                                                                                                                                                                                                                    'Official',
                                                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                                                                    'options '
                                                                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                                                                    'profile'},
 ('sealed-04', 'are you at least 18 years of age?'): {'answer': 'Yes',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                             'category': 'expected',
                                             'decline': True,
                                             'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'are you legally authorized to work in the country where this position is located?'): {'answer': 'Yes',
                                                                                                      'category': 'expected',
                                                                                                      'source': 'reviewed: '
                                                                                                                'captured '
                                                                                                                'options '
                                                                                                                'and '
                                                                                                                'synthetic '
                                                                                                                'profile'},
 ('sealed-04', 'company name'): {'answer': 'Example Labs',
                                 'category': 'expected',
                                 'source': 'experience[0].organization'},
 ('sealed-04', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-04', 'current role'): {'answer': 'Current role',
                                 'category': 'expected',
                                 'members': {'current role': 'selected'},
                                 'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'degree'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-04', 'discipline'): {'answer': 'Computer Science',
                               'category': 'expected',
                               'source': 'education[0].field_of_study'},
 ('sealed-04', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-04', 'end date month'): {'category': 'drafted',
                                   'source': 'reviewed: no verified fact settles this selection'},
 ('sealed-04', 'end date year'): {'category': 'drafted',
                                  'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-04', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-04', 'gender'): {'answer': 'Decline To Self Identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'have you previously been employed by coinbase in any capacity?'): {'answer': 'No',
                                                                                   'category': 'expected',
                                                                                   'source': 'reviewed: captured '
                                                                                             'options and synthetic '
                                                                                             'profile'},
 ('sealed-04', 'how did you hear about this job?'): {'answer': 'LinkedIn',
                                                     'category': 'expected',
                                                     'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'i am available to begin a potential full-time role before september 2028.'): {'category': 'drafted',
                                                                                              'source': 'reviewed: no '
                                                                                                        'verified fact '
                                                                                                        'settles this '
                                                                                                        'selection'},
 ('sealed-04', 'i understand that coinbase may use ai tools to assist in the application and interview process.'): {'answer': 'Yes',
                                                                                                                    'category': 'expected',
                                                                                                                    'source': 'reviewed: '
                                                                                                                              'captured '
                                                                                                                              'options '
                                                                                                                              'and '
                                                                                                                              'synthetic '
                                                                                                                              'profile'},
 ('sealed-04', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-04', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                         'category': 'expected',
                                         'source': 'links.linkedin'},
 ('sealed-04', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-04', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-04', 'please confirm receipt of the above linked global data privacy notice and us arbitration agreement.'): {'answer': 'Confirmed',
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'captured '
                                                                                                                                  'options '
                                                                                                                                  'and '
                                                                                                                                  'synthetic '
                                                                                                                                  'profile'},
 ('sealed-04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-04', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-04', "select the primary team you'd like to be considered for"): {'category': 'drafted',
                                                                            'source': 'reviewed: no verified fact '
                                                                                      'settles this selection'},
 ('sealed-04', 'start date month'): {'answer': 'January',
                                     'category': 'expected',
                                     'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'start date year'): {'answer': '2024', 'category': 'expected', 'source': 'experience[0].start_date'},
 ('sealed-04', 'title'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-04', 'to your knowledge, do you or a close relative currently hold a role, have a significant financial interest in, or maintain a close personal relationship with a senior leader at a company connected to coinbase that could create an actual or perceived conflict of interest?'): {'answer': 'No',
                                                                                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                              'captured '
                                                                                                                                                                                                                                                                                                              'options '
                                                                                                                                                                                                                                                                                                              'and '
                                                                                                                                                                                                                                                                                                              'synthetic '
                                                                                                                                                                                                                                                                                                              'profile'},
 ('sealed-04', 'to your knowledge, were you referred to this position by a senior leader or decision‑maker at a current or prospective institutional client, business partner, or vendor of coinbase?'): {'answer': 'No',
                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                    'options '
                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                    'profile'},
 ('sealed-04', 'veteran status'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-04', 'which of the following best describes how you use ai tools today?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: no verified '
                                                                                                'fact settles this '
                                                                                                'selection'},
 ('sealed-04', 'will you require sponsorship for employment visa status now or in the future?'): {'answer': 'No',
                                                                                                  'category': 'expected',
                                                                                                  'source': 'reviewed: '
                                                                                                            'captured '
                                                                                                            'options '
                                                                                                            'and '
                                                                                                            'synthetic '
                                                                                                            'profile'},
 ('sealed-05', "are you currently pursuing a bachelor's or master's degree?"): {'answer': "Bachelor's",
                                                                                'category': 'expected',
                                                                                'source': 'reviewed: captured options '
                                                                                          'and synthetic profile'},
 ('sealed-05', 'are you legally authorized to work in the country in which you are applying for a position?'): {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'profile'},
 ('sealed-05', 'by checking this box, i consent to pinterest collecting, storing, and processing my responses to the demographic data surveys above.'): {'category': 'drafted',
                                                                                                                                                         'members': {'by checking this box, i consent to pinterest collecting, storing, and processing my responses to the demographic data surveys above.': 'unselected'},
                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                   'no '
                                                                                                                                                                   'verified '
                                                                                                                                                                   'fact '
                                                                                                                                                                   'settles '
                                                                                                                                                                   'this '
                                                                                                                                                                   'option '
                                                                                                                                                                   'group'},
 ('sealed-05', 'by june 2029, will you obtain a bachelor’s degree in computer science or a related field at an accredited four year institution?'): {'category': 'drafted',
                                                                                                                                                     'source': 'reviewed: '
                                                                                                                                                               'no '
                                                                                                                                                               'verified '
                                                                                                                                                               'fact '
                                                                                                                                                               'settles '
                                                                                                                                                               'this '
                                                                                                                                                               'selection'},
 ('sealed-05', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-05', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-05', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-05', 'gender'): {'answer': "I don't wish to answer",
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-05', 'if you do require employee sponsorship or assistance for work authorization, please list the type of support you may require.'): {'blank': True,
                                                                                                                                                  'category': 'expected',
                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                            'optional '
                                                                                                                                                            'field '
                                                                                                                                                            'remains '
                                                                                                                                                            'empty'},
 ('sealed-05', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-05', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-05', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-05', 'our internship roles may be remote or hybrid depending on team and location. hybrid roles may require some in-office attendance during the internship. if you’re matched to a hybrid role, would you be able to meet this requirement?'): {'answer': 'San '
                                                                                                                                                                                                                                                                     'Francisco, '
                                                                                                                                                                                                                                                                     'California, '
                                                                                                                                                                                                                                                                     'United '
                                                                                                                                                                                                                                                                     'States',
                                                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                                                           'source': 'contact.city/region/country'},
 ('sealed-05', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-05', 'race/ethnicity'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-05', 'the start date for this role falls in 2027. are you able to start between january 2027 and september 2027?'): {'category': 'drafted',
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'no '
                                                                                                                                         'verified '
                                                                                                                                         'fact '
                                                                                                                                         'settles '
                                                                                                                                         'this '
                                                                                                                                         'selection'},
 ('sealed-05', 'this role applies only to students currently enrolled in a school or education program. are you currently enrolled in a school or education program?'): {'answer': 'University '
                                                                                                                                                                                   'of '
                                                                                                                                                                                   'Oxford',
                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                         'source': 'education[0].institution'},
 ('sealed-05', 'veteran status'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-05', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-05', 'what is your preferred office location?'): {'answer': 'San Francisco, California, United States',
                                                            'category': 'expected',
                                                            'source': 'contact.city/region/country'},
 ('sealed-05', 'what type of engineering are you primarily interested in?'): {'category': 'drafted',
                                                                              'source': 'reviewed: no verified fact '
                                                                                        'settles this selection'},
 ('sealed-05', 'what u.s state do you currently reside in?'): {'answer': 'California',
                                                               'category': 'expected',
                                                               'source': 'reviewed: captured options and synthetic '
                                                                         'profile'},
 ('sealed-05', 'will you now or in the future require employer sponsorship or other employer assistance to obtain, extend, or maintain authorization to work in the country in which you are applying for a position?'): {'answer': 'No',
                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'captured '
                                                                                                                                                                                                                                    'options '
                                                                                                                                                                                                                                    'and '
                                                                                                                                                                                                                                    'synthetic '
                                                                                                                                                                                                                                    'profile'},
 ('sealed-06', 'are you currently pursuing a masters degree?'): {'blank': True,
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: optional field remains empty'},
 ('sealed-06', 'are you legally authorized to work in the country in which you are applying for a position?'): {'answer': 'Yes',
                                                                                                                'category': 'expected',
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'profile'},
 ('sealed-06', 'by checking this box, i consent to pinterest collecting, storing, and processing my responses to the demographic data surveys above.'): {'category': 'drafted',
                                                                                                                                                         'members': {'by checking this box, i consent to pinterest collecting, storing, and processing my responses to the demographic data surveys above.': 'unselected'},
                                                                                                                                                         'source': 'reviewed: '
                                                                                                                                                                   'no '
                                                                                                                                                                   'verified '
                                                                                                                                                                   'fact '
                                                                                                                                                                   'settles '
                                                                                                                                                                   'this '
                                                                                                                                                                   'option '
                                                                                                                                                                   'group'},
 ('sealed-06', 'by june 2030, will you have your masters degree in data science or a related field at an accredited four year institution?'): {'category': 'drafted',
                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                         'no '
                                                                                                                                                         'verified '
                                                                                                                                                         'fact '
                                                                                                                                                         'settles '
                                                                                                                                                         'this '
                                                                                                                                                         'selection'},
 ('sealed-06', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-06', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-06', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-06', 'gender'): {'answer': "I don't wish to answer",
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-06', 'if you do require employee sponsorship or assistance for work authorization, please list the type of support you may require.'): {'by_label': {'if you do require employee sponsorship or assistance for work authorization, please list the type of support you may require.': {'blank': True,
                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                           'optional '
                                                                                                                                                                                                                                                                                                           'field '
                                                                                                                                                                                                                                                                                                           'remains '
                                                                                                                                                                                                                                                                                                           'empty'}},
                                                                                                                                                  'category': 'drafted',
                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                            'multiple '
                                                                                                                                                            'controls '
                                                                                                                                                            'under '
                                                                                                                                                            'one '
                                                                                                                                                            'heading'},
 ('sealed-06', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-06', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-06', 'location (city)'): {'answer': 'San Francisco, California, United States',
                                    'category': 'expected',
                                    'source': 'contact.city/region/country'},
 ('sealed-06', 'phone'): {'by_label': {'country': {'answer': 'United States +1',
                                                   'category': 'expected',
                                                   'source': 'reviewed: captured options and synthetic profile'},
                                       'phone': {'answer': '+14155550139',
                                                 'category': 'expected',
                                                 'source': 'contact.phone'}},
                          'category': 'drafted',
                          'source': 'reviewed: multiple controls under one heading'},
 ('sealed-06', 'race/ethnicity'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-06', 'this role applies only to students currently enrolled in a school or education program. are you currently enrolled in a school or education program?'): {'answer': 'University '
                                                                                                                                                                                   'of '
                                                                                                                                                                                   'Oxford',
                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                         'source': 'education[0].institution'},
 ('sealed-06', 'veteran status'): {'answer': "I don't wish to answer",
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-06', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-06', 'what u.s state do you currently reside in?'): {'answer': 'California',
                                                               'category': 'expected',
                                                               'source': 'reviewed: captured options and synthetic '
                                                                         'profile'},
 ('sealed-06', 'will you now or in the future require employer sponsorship or other employer assistance to obtain, extend, or maintain authorization to work in the country in which you are applying for a position?'): {'by_label': {'will you now or in the future require employer sponsorship or other employer assistance to obtain, extend, or maintain authorization to work in the country in which you are applying for a position?': {'answer': 'No',
                                                                                                                                                                                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                           'profile'}},
                                                                                                                                                                                                                          'category': 'drafted',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'multiple '
                                                                                                                                                                                                                                    'controls '
                                                                                                                                                                                                                                    'under '
                                                                                                                                                                                                                                    'one '
                                                                                                                                                                                                                                    'heading'},
 ('sealed-07', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-07', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-07', 'do you currently live or are willing to relocate within a 45 minute commute of nyc?'): {'answer': 'Yes',
                                                                                                        'category': 'expected',
                                                                                                        'members': {'no': 'unselected',
                                                                                                                    'yes': 'selected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'captured '
                                                                                                                  'options '
                                                                                                                  'and '
                                                                                                                  'synthetic '
                                                                                                                  'profile'},
 ('sealed-07', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-07', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-07', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-07', 'how did you hear about veeva?'): {'answer': 'LinkedIn',
                                                  'category': 'expected',
                                                  'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-07', 'if you selected other, please indicate your field of study'): {'answer': 'Computer Science',
                                                                               'category': 'expected',
                                                                               'source': 'education[0].field_of_study'},
 ('sealed-07', 'if you selected other, please share how you first learned about veeva'): {'blank': True,
                                                                                          'category': 'expected',
                                                                                          'source': 'reviewed: '
                                                                                                    'optional field '
                                                                                                    'remains empty'},
 ('sealed-07', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-07', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-07', 'please select your college or university'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'reviewed: optional field remains empty'},
 ('sealed-07', 'please select your field of study'): {'answer': 'Engineering – Computer Science & Technology',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-07', 'please specify how many years of full-time, post-graduate work experience you have'): {'answer': 'More '
                                                                                                                 'than '
                                                                                                                 '2 '
                                                                                                                 'years',
                                                                                                       'category': 'expected',
                                                                                                       'members': {'0 years': 'unselected',
                                                                                                                   '1-2 years': 'unselected',
                                                                                                                   'more than 2 years': 'selected'},
                                                                                                       'source': 'reviewed: '
                                                                                                                 'captured '
                                                                                                                 'options '
                                                                                                                 'and '
                                                                                                                 'synthetic '
                                                                                                                 'profile'},
 ('sealed-07', 'please specify the overall average grade (gpa) for your last/current degree'): {'category': 'drafted',
                                                                                                'members': {'2.7 - 2.99': 'unselected',
                                                                                                            '3.0 - 3.29': 'unselected',
                                                                                                            '3.3 - 3.69': 'unselected',
                                                                                                            '3.7 - 4.0': 'unselected',
                                                                                                            'below 2.7': 'unselected'},
                                                                                                'source': 'reviewed: '
                                                                                                          'no verified '
                                                                                                          'fact '
                                                                                                          'settles '
                                                                                                          'this option '
                                                                                                          'group'},
 ('sealed-07', 'please upload your most recent transcript'): {'blank': True,
                                                              'category': 'expected',
                                                              'source': 'reviewed: optional file remains empty'},
 ('sealed-07', 'question 1: briefly tell us about yourself. what makes you unique, and what are one or two key events that helped shape who you are? (1000 character max)'): {'blank': True,
                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                        'optional '
                                                                                                                                                                                        'field '
                                                                                                                                                                                        'remains '
                                                                                                                                                                                        'empty'},
 ('sealed-07', 'question 2: tell us about some of the jobs you had as a younger person. what was the job, at what age, and what is something you learned? if you didn’t have any jobs, what kept you busy? (1000 character max)'): {'blank': True,
                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                              'optional '
                                                                                                                                                                                                                                              'field '
                                                                                                                                                                                                                                              'remains '
                                                                                                                                                                                                                                              'empty'},
 ('sealed-07', 'race'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-07', 'stay connected | to ensure you receive status updates and interview invitations, please add no-reply@hire.lever.co to your safe sender list and check your spam/junk folders regularly.'): {'category': 'drafted',
                                                                                                                                                                                                            'members': {'i understand that next steps will be sent via email and i have marked the sender address above as safe.': 'unselected'},
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'no '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'settles '
                                                                                                                                                                                                                      'this '
                                                                                                                                                                                                                      'option '
                                                                                                                                                                                                                      'group'},
 ('sealed-07', 'veteran status'): {'answer': 'Decline to self-identify',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-07', 'when would you be available to start in this role?'): {'category': 'drafted',
                                                                       'members': {'july 2027': 'unselected'},
                                                                       'source': 'reviewed: no verified fact settles '
                                                                                 'this option group'},
 ('sealed-07', 'will you now or in the future require sponsorship for work authorization?'): {'answer': ['no'],
                                                                                              'category': 'expected',
                                                                                              'members': {'no': 'selected',
                                                                                                          'yes': 'unselected'},
                                                                                              'source': 'review: US '
                                                                                                        'citizen, US '
                                                                                                        'job: no '
                                                                                                        'sponsorship'},
 ('sealed-07', 'yes, veeva systems can contact me about future job opportunities for up to 2 years privacy policy'): {'answer': 'Yes, '
                                                                                                                                'Veeva '
                                                                                                                                'Systems '
                                                                                                                                'can '
                                                                                                                                'contact '
                                                                                                                                'me '
                                                                                                                                'about '
                                                                                                                                'future '
                                                                                                                                'job '
                                                                                                                                'opportunities '
                                                                                                                                'for '
                                                                                                                                'up '
                                                                                                                                'to '
                                                                                                                                '2 '
                                                                                                                                'years '
                                                                                                                                'Privacy '
                                                                                                                                'policy',
                                                                                                                      'category': 'expected',
                                                                                                                      'members': {'yes, veeva systems can contact me about future job opportunities for up to 2 years privacy policy': 'selected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'captured '
                                                                                                                                'options '
                                                                                                                                'and '
                                                                                                                                'synthetic '
                                                                                                                                'profile'},
 ('sealed-08', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-08', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-08', 'do you currently live or are willing to relocate within a 45 minute commute of boston?'): {'answer': 'Yes',
                                                                                                           'category': 'expected',
                                                                                                           'members': {'no': 'unselected',
                                                                                                                       'yes': 'selected'},
                                                                                                           'source': 'reviewed: '
                                                                                                                     'captured '
                                                                                                                     'options '
                                                                                                                     'and '
                                                                                                                     'synthetic '
                                                                                                                     'profile'},
 ('sealed-08', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-08', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-08', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-08', 'how did you hear about veeva?'): {'answer': 'LinkedIn',
                                                  'category': 'expected',
                                                  'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-08', 'if you selected other, please indicate your field of study'): {'answer': 'Computer Science',
                                                                               'category': 'expected',
                                                                               'source': 'education[0].field_of_study'},
 ('sealed-08', 'if you selected other, please share how you first learned about veeva'): {'blank': True,
                                                                                          'category': 'expected',
                                                                                          'source': 'reviewed: '
                                                                                                    'optional field '
                                                                                                    'remains empty'},
 ('sealed-08', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-08', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-08', 'please select your college or university'): {'blank': True,
                                                             'category': 'expected',
                                                             'source': 'reviewed: optional field remains empty'},
 ('sealed-08', 'please select your field of study'): {'answer': 'Engineering – Computer Science & Technology',
                                                      'category': 'expected',
                                                      'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-08', 'please specify how many years of full-time, post-graduate work experience you have'): {'answer': 'More '
                                                                                                                 'than '
                                                                                                                 '2 '
                                                                                                                 'years',
                                                                                                       'category': 'expected',
                                                                                                       'members': {'0 years': 'unselected',
                                                                                                                   '1-2 years': 'unselected',
                                                                                                                   'more than 2 years': 'selected'},
                                                                                                       'source': 'reviewed: '
                                                                                                                 'captured '
                                                                                                                 'options '
                                                                                                                 'and '
                                                                                                                 'synthetic '
                                                                                                                 'profile'},
 ('sealed-08', 'please specify the overall average grade (gpa) for your last/current degree'): {'category': 'drafted',
                                                                                                'members': {'2.7 - 2.99': 'unselected',
                                                                                                            '3.0 - 3.29': 'unselected',
                                                                                                            '3.3 - 3.69': 'unselected',
                                                                                                            '3.7 - 4.0': 'unselected',
                                                                                                            'below 2.7': 'unselected'},
                                                                                                'source': 'reviewed: '
                                                                                                          'no verified '
                                                                                                          'fact '
                                                                                                          'settles '
                                                                                                          'this option '
                                                                                                          'group'},
 ('sealed-08', 'please upload your most recent transcript'): {'blank': True,
                                                              'category': 'expected',
                                                              'source': 'reviewed: optional file remains empty'},
 ('sealed-08', 'question 1: briefly tell us about yourself. what makes you unique, and what are one or two key events that helped shape who you are? (1000 character max)'): {'blank': True,
                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                        'optional '
                                                                                                                                                                                        'field '
                                                                                                                                                                                        'remains '
                                                                                                                                                                                        'empty'},
 ('sealed-08', 'question 2: tell us about some of the jobs you had as a younger person. what was the job, at what age, and what is something you learned? if you didn’t have any jobs, what kept you busy? (1000 character max)'): {'blank': True,
                                                                                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                                                                                              'optional '
                                                                                                                                                                                                                                              'field '
                                                                                                                                                                                                                                              'remains '
                                                                                                                                                                                                                                              'empty'},
 ('sealed-08', 'race'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-08', 'stay connected | to ensure you receive status updates and interview invitations, please add no-reply@hire.lever.co to your safe sender list and check your spam/junk folders regularly.'): {'category': 'drafted',
                                                                                                                                                                                                            'members': {'i understand that next steps will be sent via email and i have marked the sender address above as safe.': 'unselected'},
                                                                                                                                                                                                            'source': 'reviewed: '
                                                                                                                                                                                                                      'no '
                                                                                                                                                                                                                      'verified '
                                                                                                                                                                                                                      'fact '
                                                                                                                                                                                                                      'settles '
                                                                                                                                                                                                                      'this '
                                                                                                                                                                                                                      'option '
                                                                                                                                                                                                                      'group'},
 ('sealed-08', 'veteran status'): {'answer': 'Decline to self-identify',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-08', 'when would you be available to start in this role?'): {'category': 'drafted',
                                                                       'members': {'july 2027': 'unselected'},
                                                                       'source': 'reviewed: no verified fact settles '
                                                                                 'this option group'},
 ('sealed-08', 'will you now or in the future require sponsorship for work authorization?'): {'answer': ['no'],
                                                                                              'category': 'expected',
                                                                                              'members': {'no': 'selected',
                                                                                                          'yes': 'unselected'},
                                                                                              'source': 'review: US '
                                                                                                        'citizen, US '
                                                                                                        'job: no '
                                                                                                        'sponsorship'},
 ('sealed-08', 'yes, veeva systems can contact me about future job opportunities for up to 2 years privacy policy'): {'answer': 'Yes, '
                                                                                                                                'Veeva '
                                                                                                                                'Systems '
                                                                                                                                'can '
                                                                                                                                'contact '
                                                                                                                                'me '
                                                                                                                                'about '
                                                                                                                                'future '
                                                                                                                                'job '
                                                                                                                                'opportunities '
                                                                                                                                'for '
                                                                                                                                'up '
                                                                                                                                'to '
                                                                                                                                '2 '
                                                                                                                                'years '
                                                                                                                                'Privacy '
                                                                                                                                'policy',
                                                                                                                      'category': 'expected',
                                                                                                                      'members': {'yes, veeva systems can contact me about future job opportunities for up to 2 years privacy policy': 'selected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'captured '
                                                                                                                                'options '
                                                                                                                                'and '
                                                                                                                                'synthetic '
                                                                                                                                'profile'},
 ('sealed-09', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-09', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-09', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-09', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-10', 'are you able to consistently work in person at our greensboro, nc office for at least 20 hours per week during our regular business hours, monday–friday, 8:00 a.m.–5:00 p.m., throughout the internship?'): {'answer': 'Yes',
                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                              'members': {'no': 'unselected',
                                                                                                                                                                                                                                          'yes': 'selected'},
                                                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                                                        'captured '
                                                                                                                                                                                                                                        'options '
                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                                                                        'profile'},
 ('sealed-10', 'are you currently authorized to work in the united states without current or future visa sponsorship?'): {'answer': 'Yes',
                                                                                                                          'category': 'expected',
                                                                                                                          'members': {'no': 'unselected',
                                                                                                                                      'yes': 'selected'},
                                                                                                                          'source': 'reviewed: '
                                                                                                                                    'captured '
                                                                                                                                    'options '
                                                                                                                                    'and '
                                                                                                                                    'synthetic '
                                                                                                                                    'profile'},
 ('sealed-10', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                             'category': 'expected',
                                                                             'members': {'no': 'unselected',
                                                                                         'yes': 'selected'},
                                                                             'source': 'reviewed: captured options and '
                                                                                       'synthetic profile'},
 ('sealed-10', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-10', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-10', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-10', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-10', 'github url'): {'answer': 'https://github.com/example-candidate',
                               'category': 'expected',
                               'source': 'links.github'},
 ('sealed-10', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-10', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-10', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-10', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-10', 'race'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-10', 'twitter url'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('sealed-10', 'veteran status'): {'answer': 'Decline to self-identify',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-10', 'what is your current major or field of study? please include any minor or area of concentration, if applicable.'): {'answer': 'Computer '
                                                                                                                                              'Science',
                                                                                                                                    'category': 'expected',
                                                                                                                                    'source': 'education[0].field_of_study'},
 ('sealed-10', 'what will your college or university academic standing be at the start of the internship?'): {'answer': 'Senior',
                                                                                                              'category': 'expected',
                                                                                                              'members': {'freshmen': 'unselected',
                                                                                                                          'graduate student': 'unselected',
                                                                                                                          'junior': 'unselected',
                                                                                                                          'not currently enrolled in a college or university': 'unselected',
                                                                                                                          'senior': 'selected',
                                                                                                                          'sophomore': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'captured '
                                                                                                                        'options '
                                                                                                                        'and '
                                                                                                                        'synthetic '
                                                                                                                        'profile'},
 ('sealed-11', 'are you able to commit to a 6-month, full-time internship? if not, please let us know the maximum commitment you can offer in terms of schedule (full-time vs. part-time) and overall duration of internship.'): {'blank': True,
                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                            'optional '
                                                                                                                                                                                                                                            'field '
                                                                                                                                                                                                                                            'remains '
                                                                                                                                                                                                                                            'empty'},
 ('sealed-11', 'are you currently authorized to work lawfully in the united states?'): {'answer': 'Yes, I am '
                                                                                                  'authorized to work '
                                                                                                  'in the U.S. and do '
                                                                                                  'not require '
                                                                                                  'sponsorship',
                                                                                        'category': 'expected',
                                                                                        'source': 'review: US citizen, '
                                                                                                  'no sponsorship'},
 ('sealed-11', 'confirmation of information provided'): {'category': 'held_for_approval',
                                                         'members': {'i hereby confirm that all information provided to shopback group, including but not limited to the information provided above, the information represented on my linkedin profile, the information stated on my resume, and any other information provided in connection with my employment application, is true and accurate.': 'unselected'},
                                                         'source': 'policy: truthfulness certification requires '
                                                                   'approval'},
 ('sealed-11', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-11', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-11', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-11', 'github / portfolio url'): {'answer': 'https://github.com/example-candidate',
                                           'category': 'expected',
                                           'source': 'links.github'},
 ('sealed-11', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-11', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-11', 'preferred work arrangement'): {'category': 'drafted',
                                               'members': {'currently based in austin, texas': 'unselected',
                                                           'open to relocate to austin, texas for the right opportunity': 'unselected',
                                                           'open to remote based work arrangements with frequent travel (50%) to austin, texas': 'unselected'},
                                               'source': 'reviewed: no verified fact settles this option group'},
 ('sealed-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-11', 'when is your earliest availability to start your internship (eg. sep 2027)?'): {'category': 'drafted',
                                                                                                'source': 'policy: '
                                                                                                          'applicant-only'},
 ('sealed-11', 'yes, shopback can contact me about future job opportunities for up to 4 years privacy policy'): {'answer': 'Yes, '
                                                                                                                           'ShopBack '
                                                                                                                           'can '
                                                                                                                           'contact '
                                                                                                                           'me '
                                                                                                                           'about '
                                                                                                                           'future '
                                                                                                                           'job '
                                                                                                                           'opportunities '
                                                                                                                           'for '
                                                                                                                           'up '
                                                                                                                           'to '
                                                                                                                           '4 '
                                                                                                                           'years '
                                                                                                                           'Privacy '
                                                                                                                           'policy',
                                                                                                                 'category': 'expected',
                                                                                                                 'members': {'yes, shopback can contact me about future job opportunities for up to 4 years privacy policy': 'selected'},
                                                                                                                 'source': 'reviewed: '
                                                                                                                           'captured '
                                                                                                                           'options '
                                                                                                                           'and '
                                                                                                                           'synthetic '
                                                                                                                           'profile'},
 ('sealed-12', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-12', 'are you authorized to work lawfully in the united states?'): {'answer': 'Yes',
                                                                              'category': 'expected',
                                                                              'source': 'reviewed: captured options '
                                                                                        'and synthetic profile'},
 ('sealed-12', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-12', 'degree type'): {'answer': 'Undergraduate/Bachelors',
                                'category': 'expected',
                                'members': {"master's": 'unselected',
                                            'mba': 'unselected',
                                            'phd': 'unselected',
                                            'undergraduate/bachelors': 'selected'},
                                'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-12', 'do you have experience with llms?'): {'category': 'drafted',
                                                      'source': 'reviewed: no verified fact settles this selection'},
 ('sealed-12', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-12', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-12', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-12', 'github link'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('sealed-12', 'graduation date'): {'answer': 'May 2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('sealed-12', 'have you built a personal project using llm’s?'): {'category': 'drafted',
                                                                   'source': 'reviewed: no verified fact settles this '
                                                                             'selection'},
 ('sealed-12', 'how did you hear about this opportunity? (select all that apply)'): {'answer': 'LinkedIn',
                                                                                     'category': 'expected',
                                                                                     'members': {'billboard/outdoor ads': 'unselected',
                                                                                                 'conference or meetup': 'unselected',
                                                                                                 'glassdoor': 'unselected',
                                                                                                 'linkedin': 'selected',
                                                                                                 'notion blog': 'unselected',
                                                                                                 'notion employee': 'unselected',
                                                                                                 'notion website': 'unselected'},
                                                                                     'source': 'reviewed: captured '
                                                                                               'options and synthetic '
                                                                                               'profile'},
 ('sealed-12', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-12', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-12', 'please describe your ai experience.'): {'category': 'drafted',
                                                        'source': 'reviewed: no verified fact or unique standing '
                                                                  'essay'},
 ('sealed-12', 'please indicate all of the locations that you would be interested in relocating to for this position.'): {'category': 'drafted',
                                                                                                                          'members': {'new york, ny': 'unselected',
                                                                                                                                      'san francisco, ca': 'unselected'},
                                                                                                                          'source': 'reviewed: '
                                                                                                                                    'no '
                                                                                                                                    'verified '
                                                                                                                                    'fact '
                                                                                                                                    'settles '
                                                                                                                                    'this '
                                                                                                                                    'option '
                                                                                                                                    'group'},
 ('sealed-12', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-12', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-12', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-12', 'this role requires that you are willing to relocate to one of the following locations new york, ny, usa or san francisco, ca, usa. please confirm that you are willing to relocate for this role?'): {'answer': 'Yes',
                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                'options '
                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                'profile'},
 ('sealed-12', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-12', 'we work from our offices on mondays, tuesdays, and thursdays (anchor days). if you need an accommodation, we’ll partner with you and explore reasonable options consistent with applicable law. are you able to commit to working from one of our offices on anchor days each week?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                  'captured '
                                                                                                                                                                                                                                                                                                                  'options '
                                                                                                                                                                                                                                                                                                                  'and '
                                                                                                                                                                                                                                                                                                                  'synthetic '
                                                                                                                                                                                                                                                                                                                  'profile'},
 ('sealed-12', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                     'source': 'reviewed: no verified '
                                                                                               'fact or unique '
                                                                                               'standing essay'},
 ('sealed-12', 'what pronouns would you like our team to use when addressing you?'): {'category': 'drafted',
                                                                                      'members': {'he/him': 'unselected',
                                                                                                  'not represented here': 'unselected',
                                                                                                  'prefer not to say': 'unselected',
                                                                                                  'she/her': 'unselected',
                                                                                                  'they/them': 'unselected'},
                                                                                      'source': 'reviewed: no verified '
                                                                                                'fact settles this '
                                                                                                'option group'},
 ('sealed-12', 'why do you want to work at notion?'): {'answer': 'I want to join Notion as a Software Engineer, Early '
                                                                 'Career (AI) because the team builds products I use '
                                                                 'and admire, and my work at Example Labs shipping '
                                                                 'reliable Python services has prepared me to '
                                                                 'contribute from the first week.',
                                                       'category': 'expected',
                                                       'source': 'standing:essay_templates.why_company'},
 ('sealed-12', 'will you now or at any time in the future require sponsorship for employment visa status (e.g. h1b, opt)?'): {'answer': 'None',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {'h1b': 'unselected',
                                                                                                                                          'none': 'selected',
                                                                                                                                          'opt': 'unselected',
                                                                                                                                          'other': 'unselected',
                                                                                                                                          'tn': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'profile'},
 ('sealed-13', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-13', 'are you authorized to work lawfully in the united states?'): {'answer': 'Yes',
                                                                              'category': 'expected',
                                                                              'source': 'reviewed: captured options '
                                                                                        'and synthetic profile'},
 ('sealed-13', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-13', 'degree type'): {'answer': 'Undergraduate/Bachelors',
                                'category': 'expected',
                                'members': {"master's": 'unselected',
                                            'mba': 'unselected',
                                            'phd': 'unselected',
                                            'undergraduate/bachelors': 'selected'},
                                'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-13', 'for this specific internship, will you require any of the below sponsorship for employment?'): {'answer': 'None',
                                                                                                                'category': 'expected',
                                                                                                                'members': {'f1': 'unselected',
                                                                                                                            'j1': 'unselected',
                                                                                                                            'none': 'selected',
                                                                                                                            'other': 'unselected'},
                                                                                                                'source': 'reviewed: '
                                                                                                                          'captured '
                                                                                                                          'options '
                                                                                                                          'and '
                                                                                                                          'synthetic '
                                                                                                                          'profile'},
 ('sealed-13', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-13', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-13', 'github link'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('sealed-13', 'graduation date'): {'answer': 'May 2027', 'category': 'expected', 'source': 'education[0].end_date'},
 ('sealed-13', 'how did you hear about this opportunity? (select all that apply)'): {'answer': 'LinkedIn',
                                                                                     'category': 'expected',
                                                                                     'members': {'billboard/outdoor ads': 'unselected',
                                                                                                 'conference or meetup': 'unselected',
                                                                                                 'glassdoor': 'unselected',
                                                                                                 'linkedin': 'selected',
                                                                                                 'notion blog': 'unselected',
                                                                                                 'notion employee': 'unselected',
                                                                                                 'notion website': 'unselected'},
                                                                                     'source': 'reviewed: captured '
                                                                                               'options and synthetic '
                                                                                               'profile'},
 ('sealed-13', 'how many prior internships have you had?'): {'category': 'drafted',
                                                             'members': {'0': 'unselected',
                                                                         '1': 'unselected',
                                                                         '2': 'unselected',
                                                                         '3+': 'unselected'},
                                                             'source': 'reviewed: no verified fact settles this option '
                                                                       'group'},
 ('sealed-13', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-13', 'please indicate all of the locations that you would be interested in relocating to for this position.'): {'category': 'drafted',
                                                                                                                          'members': {'new york, ny': 'unselected',
                                                                                                                                      'san francisco, ca': 'unselected'},
                                                                                                                          'source': 'reviewed: '
                                                                                                                                    'no '
                                                                                                                                    'verified '
                                                                                                                                    'fact '
                                                                                                                                    'settles '
                                                                                                                                    'this '
                                                                                                                                    'option '
                                                                                                                                    'group'},
 ('sealed-13', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-13', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-13', 'school'): {'answer': 'University of Oxford',
                           'category': 'expected',
                           'source': 'education[0].institution'},
 ('sealed-13', 'this role requires that you are willing to relocate to one of the following locations new york, ny, usa or san francisco, ca, usa. please confirm that you are willing to relocate for this role?'): {'answer': 'Yes',
                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                'captured '
                                                                                                                                                                                                                                'options '
                                                                                                                                                                                                                                'and '
                                                                                                                                                                                                                                'synthetic '
                                                                                                                                                                                                                                'profile'},
 ('sealed-13', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-13', 'we work from our offices on mondays, tuesdays, and thursdays (anchor days). if you need an accommodation, we’ll partner with you and explore reasonable options consistent with applicable law. are you able to commit to working from one of our offices on anchor days each week?'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                        'category': 'expected',
                                                                                                                                                                                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                  'captured '
                                                                                                                                                                                                                                                                                                                  'options '
                                                                                                                                                                                                                                                                                                                  'and '
                                                                                                                                                                                                                                                                                                                  'synthetic '
                                                                                                                                                                                                                                                                                                                  'profile'},
 ('sealed-13', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                     'source': 'reviewed: no verified '
                                                                                               'fact or unique '
                                                                                               'standing essay'},
 ('sealed-13', 'what pronouns would you like our team to use when addressing you?'): {'category': 'drafted',
                                                                                      'members': {'he/him': 'unselected',
                                                                                                  'not represented here': 'unselected',
                                                                                                  'prefer not to say': 'unselected',
                                                                                                  'she/her': 'unselected',
                                                                                                  'they/them': 'unselected'},
                                                                                      'source': 'reviewed: no verified '
                                                                                                'fact settles this '
                                                                                                'option group'},
 ('sealed-13', 'what type of engineering role are you interested in?'): {'category': 'drafted',
                                                                         'members': {'ai': 'unselected',
                                                                                     'android': 'unselected',
                                                                                     'data': 'unselected',
                                                                                     'growth': 'unselected',
                                                                                     'infra': 'unselected',
                                                                                     'ios': 'unselected',
                                                                                     'product': 'unselected',
                                                                                     'security': 'unselected'},
                                                                         'source': 'reviewed: no verified fact settles '
                                                                                   'this option group'},
 ('sealed-13', 'why do you want to work at notion?'): {'answer': 'I want to join Notion as a Software Engineer Intern '
                                                                 '(Summer 2027) because the team builds products I use '
                                                                 'and admire, and my work at Example Labs shipping '
                                                                 'reliable Python services has prepared me to '
                                                                 'contribute from the first week.',
                                                       'category': 'expected',
                                                       'source': 'standing:essay_templates.why_company'},
 ('sealed-13', 'will you now or at any time in the future require sponsorship for employment visa status (e.g. h1b, opt)?'): {'answer': 'None',
                                                                                                                              'category': 'expected',
                                                                                                                              'members': {'h1b': 'unselected',
                                                                                                                                          'none': 'selected',
                                                                                                                                          'opt': 'unselected',
                                                                                                                                          'other': 'unselected',
                                                                                                                                          'tn': 'unselected'},
                                                                                                                              'source': 'reviewed: '
                                                                                                                                        'captured '
                                                                                                                                        'options '
                                                                                                                                        'and '
                                                                                                                                        'synthetic '
                                                                                                                                        'profile'},
 ('sealed-14', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-14', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-14', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-14', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-14', 'name'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-14', 'optional github, project, or other links'): {'answer': 'https://github.com/example-candidate',
                                                             'category': 'expected',
                                                             'source': 'links.github'},
 ('sealed-14', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-14', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('sealed-14', 'pronouns'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('sealed-14', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-14', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-14', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-14', 'what were your top 1-2 computer science courses taken and why?'): {'category': 'drafted',
                                                                                   'source': 'reviewed: no verified '
                                                                                             'fact or unique standing '
                                                                                             'essay'},
 ('sealed-14', 'will you now, or in the future, require sponsorship for employment visa status to work in the usa?'): {'answer': 'No',
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'captured '
                                                                                                                                 'options '
                                                                                                                                 'and '
                                                                                                                                 'synthetic '
                                                                                                                                 'profile'},
 ('sealed-15', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-15', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-15', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-15', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-15', 'name'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-15', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-15', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-15', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-15', 'this position requires you to work onsite at our office in austin, tx. do you reside in austin or are you willing to relocate?'): {'answer': 'Yes',
                                                                                                                                                   'category': 'expected',
                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                             'captured '
                                                                                                                                                             'options '
                                                                                                                                                             'and '
                                                                                                                                                             'synthetic '
                                                                                                                                                             'profile'},
 ('sealed-15', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-15', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-15', 'will you now or in the future require sponsorship for employment work authorization to work in the united states, such as sponsorship for an h-1b, tn, o, l, stem opt, or other employment-based work authorization?'): {'answer': 'No',
                                                                                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                                                                                         'source': 'review: '
                                                                                                                                                                                                                                                   'US '
                                                                                                                                                                                                                                                   'citizen, '
                                                                                                                                                                                                                                                   'US '
                                                                                                                                                                                                                                                   'job: '
                                                                                                                                                                                                                                                   'no '
                                                                                                                                                                                                                                                   'sponsorship'},
 ('sealed-16', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-16', 'are you able to be in new york city for the full duration of the summer program?'): {'category': 'drafted',
                                                                                                     'source': 'reviewed: '
                                                                                                               'no '
                                                                                                               'verified '
                                                                                                               'fact '
                                                                                                               'settles '
                                                                                                               'this '
                                                                                                               'selection'},
 ('sealed-16', 'are you currently authorized to work lawfully in the united states?'): {'answer': 'Yes',
                                                                                        'category': 'expected',
                                                                                        'source': 'reviewed: captured '
                                                                                                  'options and '
                                                                                                  'synthetic profile'},
 ('sealed-16', "are you expected to complete a master's or phd program in fall 2027 or spring 2028?"): {'category': 'drafted',
                                                                                                        'source': 'reviewed: '
                                                                                                                  'no '
                                                                                                                  'verified '
                                                                                                                  'fact '
                                                                                                                  'settles '
                                                                                                                  'this '
                                                                                                                  'selection'},
 ('sealed-16', 'are you willing to relocate to nyc for this opportunity? no relocation support will be provided.'): {'answer': 'Yes',
                                                                                                                     'category': 'expected',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'captured '
                                                                                                                               'options '
                                                                                                                               'and '
                                                                                                                               'synthetic '
                                                                                                                               'profile'},
 ('sealed-16', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-16', 'full legal name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-16', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-16', 'if you answered “yes” above, please select your current immigration status from the dropdown below.'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'optional '
                                                                                                                                  'field '
                                                                                                                                  'remains '
                                                                                                                                  'empty'},
 ('sealed-16', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                             'category': 'expected',
                             'source': 'links.linkedin'},
 ('sealed-16', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-16', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('sealed-16', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-16', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-16', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-16', 'will you now or in the future require employment-based immigration sponsorship to work for our company (for example, h-1b, tn, l-1, e-3, etc.)?'): {'answer': 'No',
                                                                                                                                                                    'category': 'expected',
                                                                                                                                                                    'source': 'reviewed: '
                                                                                                                                                                              'captured '
                                                                                                                                                                              'options '
                                                                                                                                                                              'and '
                                                                                                                                                                              'synthetic '
                                                                                                                                                                              'profile'},
 ('sealed-17', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-17', 'are you related to any current saronic employees?'): {'answer': 'No',
                                                                      'category': 'expected',
                                                                      'source': 'reviewed: captured options and '
                                                                                'synthetic profile'},
 ('sealed-17', 'college/university'): {'answer': 'University of Oxford',
                                       'category': 'expected',
                                       'source': 'education[0].institution'},
 ('sealed-17', 'degree level currently pursuing'): {'answer': "Bachelor's",
                                                    'category': 'expected',
                                                    'members': {"associate's": 'unselected',
                                                                "bachelor's": 'selected',
                                                                "master's": 'unselected',
                                                                'other': 'unselected',
                                                                'phd': 'unselected'},
                                                    'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-17', 'expected graduation month'): {'answer': 'April/May/June',
                                              'category': 'expected',
                                              'members': {'april/may/june': 'selected',
                                                          'august/september': 'unselected',
                                                          'december': 'unselected'},
                                              'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'expected graduation year'): {'answer': '2027',
                                             'category': 'expected',
                                             'members': {'2026': 'unselected',
                                                         '2027': 'selected',
                                                         '2028': 'unselected',
                                                         '2029': 'unselected',
                                                         '2030': 'unselected'},
                                             'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'github profile'): {'answer': 'https://github.com/example-candidate',
                                   'category': 'expected',
                                   'source': 'links.github'},
 ('sealed-17', 'if yes, please provide the employee’s name and your relationship'): {'blank': True,
                                                                                     'category': 'expected',
                                                                                     'source': 'reviewed: optional '
                                                                                               'field remains empty'},
 ('sealed-17', 'legal first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('sealed-17', 'legal last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('sealed-17', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                     'category': 'expected',
                                     'source': 'links.linkedin'},
 ('sealed-17', 'major/field of study'): {'answer': 'Computer Science',
                                         'category': 'expected',
                                         'source': 'education[0].field_of_study'},
 ('sealed-17', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-17', 'portfolio link'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('sealed-17', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('sealed-17', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-17', 'the individual performing this role will need to access material that legally requires “u.s. person” status. a “u.s. person” must meet one of the following three criteria: 1) a u.s. citizen, 2) a legal permanent resident (also known as a green card holder), or 3) a refugee or successful asylee (someone who has completed the asylum process and formally received a grant of asylum). to ensure eligibility for this role, please confirm whether you fall into one of the three statuses above.'): {'answer': 'Yes',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'captured '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'options '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        'profile'},
 ('sealed-17', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-17', 'we require all employees onsite, in-person. are you able to accommodate an onsite full-time work schedule?'): {'answer': 'Yes',
                                                                                                                               'category': 'expected',
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'captured '
                                                                                                                                         'options '
                                                                                                                                         'and '
                                                                                                                                         'synthetic '
                                                                                                                                         'profile'},
 ('sealed-17', 'which software team(s) are you most interested in?'): {'answer': 'Open to any team/No strong '
                                                                                 'preference',
                                                                       'category': 'expected',
                                                                       'members': {'full stack': 'unselected',
                                                                                   'open to any team/no strong preference': 'selected',
                                                                                   'perception/autonomy': 'unselected',
                                                                                   'systems software': 'unselected'},
                                                                       'source': 'reviewed: captured options and '
                                                                                 'synthetic profile'},
 ('sealed-18', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-18', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-18', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-18', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-19', 'are you able to consistently work in person at our greensboro, nc office for at least 20 hours per week during our regular business hours, monday–friday, 8:00 a.m.–5:00 p.m., throughout the internship?'): {'answer': 'Yes',
                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                              'members': {'no': 'unselected',
                                                                                                                                                                                                                                          'yes': 'selected'},
                                                                                                                                                                                                                              'source': 'reviewed: '
                                                                                                                                                                                                                                        'captured '
                                                                                                                                                                                                                                        'options '
                                                                                                                                                                                                                                        'and '
                                                                                                                                                                                                                                        'synthetic '
                                                                                                                                                                                                                                        'profile'},
 ('sealed-19', 'are you currently authorized to work in the united states without current or future visa sponsorship?'): {'answer': 'Yes',
                                                                                                                          'category': 'expected',
                                                                                                                          'members': {'no': 'unselected',
                                                                                                                                      'yes': 'selected'},
                                                                                                                          'source': 'reviewed: '
                                                                                                                                    'captured '
                                                                                                                                    'options '
                                                                                                                                    'and '
                                                                                                                                    'synthetic '
                                                                                                                                    'profile'},
 ('sealed-19', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                             'category': 'expected',
                                                                             'members': {'no': 'unselected',
                                                                                         'yes': 'selected'},
                                                                             'source': 'reviewed: captured options and '
                                                                                       'synthetic profile'},
 ('sealed-19', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-19', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-19', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-19', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-19', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-19', 'github url'): {'answer': 'https://github.com/example-candidate',
                               'category': 'expected',
                               'source': 'links.github'},
 ('sealed-19', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-19', 'other website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-19', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-19', 'portfolio url'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('sealed-19', 'race'): {'answer': 'Decline to self-identify',
                         'category': 'expected',
                         'decline': True,
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-19', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-19', 'twitter url'): {'blank': True,
                                'category': 'expected',
                                'source': 'reviewed: optional field remains empty'},
 ('sealed-19', 'veteran status'): {'answer': 'Decline to self-identify',
                                   'category': 'expected',
                                   'decline': True,
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-19', 'what is your current major or field of study? please include any minor or area of concentration, if applicable.'): {'answer': 'Computer '
                                                                                                                                              'Science',
                                                                                                                                    'category': 'expected',
                                                                                                                                    'source': 'education[0].field_of_study'},
 ('sealed-19', 'what will your college or university academic standing be at the start of the internship?'): {'answer': 'Senior',
                                                                                                              'category': 'expected',
                                                                                                              'members': {'freshmen': 'unselected',
                                                                                                                          'graduate student': 'unselected',
                                                                                                                          'junior': 'unselected',
                                                                                                                          'not currently enrolled in a college or university': 'unselected',
                                                                                                                          'senior': 'selected',
                                                                                                                          'sophomore': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'captured '
                                                                                                                        'options '
                                                                                                                        'and '
                                                                                                                        'synthetic '
                                                                                                                        'profile'},
 ('sealed-20', 'confirmation of information provided'): {'category': 'held_for_approval',
                                                         'members': {'i hereby confirm that all information provided to shopback group, including but not limited to the information provided above, the information represented on my linkedin profile, the information stated on my resume, and any other information provided in connection with my employment application, is true and accurate.': 'unselected'},
                                                         'source': 'policy: truthfulness certification requires '
                                                                   'approval'},
 ('sealed-20', 'current company'): {'answer': 'Example Labs',
                                    'category': 'expected',
                                    'source': 'experience[0].organization'},
 ('sealed-20', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-20', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-20', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('sealed-20', 'github / portfolio url'): {'answer': 'https://github.com/example-candidate',
                                           'category': 'expected',
                                           'source': 'links.github'},
 ('sealed-20', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                 'category': 'expected',
                                 'source': 'links.linkedin'},
 ('sealed-20', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-20', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                              'category': 'expected',
                              'source': 'profile:synthetic resume'},
 ('sealed-20', 'which location are you currently based in?'): {'category': 'drafted',
                                                               'source': 'reviewed: no verified fact settles this '
                                                                         'selection'},
 ('sealed-20', 'yes, shopback can contact me about future job opportunities for up to 4 years privacy policy'): {'answer': 'Yes, '
                                                                                                                           'ShopBack '
                                                                                                                           'can '
                                                                                                                           'contact '
                                                                                                                           'me '
                                                                                                                           'about '
                                                                                                                           'future '
                                                                                                                           'job '
                                                                                                                           'opportunities '
                                                                                                                           'for '
                                                                                                                           'up '
                                                                                                                           'to '
                                                                                                                           '4 '
                                                                                                                           'years '
                                                                                                                           'Privacy '
                                                                                                                           'policy',
                                                                                                                 'category': 'expected',
                                                                                                                 'members': {'yes, shopback can contact me about future job opportunities for up to 4 years privacy policy': 'selected'},
                                                                                                                 'source': 'reviewed: '
                                                                                                                           'captured '
                                                                                                                           'options '
                                                                                                                           'and '
                                                                                                                           'synthetic '
                                                                                                                           'profile'},
 ('sealed-21', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional file remains empty'},
 ('sealed-21', 'cover letter'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional file remains empty'},
 ('sealed-21', 'current location'): {'answer': 'San Francisco, California, United States',
                                     'category': 'expected',
                                     'source': 'contact.city/region/country'},
 ('sealed-21', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('sealed-21', 'gender'): {'answer': 'Decline to self-identify',
                           'category': 'expected',
                           'decline': True,
                           'members': {'decline to self-identify': 'selected',
                                       'female': 'unselected',
                                       'male': 'unselected'},
                           'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-21', 'name'): {'category': 'drafted', 'source': 'reviewed: no verified fact or unique standing essay'},
 ('sealed-21', 'optional github, project, or other links'): {'answer': 'https://github.com/example-candidate',
                                                             'category': 'expected',
                                                             'source': 'links.github'},
 ('sealed-21', 'phone number'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('sealed-21', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('sealed-21', 'pronouns'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('sealed-21', 'race'): {'answer': 'Decline to self-identify',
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
                         'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-21', 'resume'): {'answer': 'morgan-example-resume.pdf',
                           'category': 'expected',
                           'source': 'profile:synthetic resume'},
 ('sealed-21', 'veteran status'): {'answer': 'I decline to self-identify for protected veteran status',
                                   'category': 'expected',
                                   'decline': True,
                                   'members': {'i am not a protected veteran': 'unselected',
                                               'i decline to self-identify for protected veteran status': 'selected',
                                               'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                   'source': 'reviewed: captured options and synthetic profile'},
 ('sealed-21', 'what were your top 1-2 computer science courses taken and why?'): {'category': 'drafted',
                                                                                   'source': 'reviewed: no verified '
                                                                                             'fact or unique standing '
                                                                                             'essay'},
 ('sealed-21', 'will you now, or in the future, require sponsorship for employment visa status to work in the usa?'): {'answer': 'No',
                                                                                                                       'category': 'expected',
                                                                                                                       'source': 'reviewed: '
                                                                                                                                 'captured '
                                                                                                                                 'options '
                                                                                                                                 'and '
                                                                                                                                 'synthetic '
                                                                                                                                 'profile'}}
