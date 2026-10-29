# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Independently reviewed held-out expectations.

Postings: 28 total (12 Greenhouse, 6 Lever, 10 Ashby). The literal below was
decided only from captured question text, synthetic-applicant-v2.json, and each
posting location; no ApplyPilot planner, classifier, or screening answer code
was run or imported.
"""
from __future__ import annotations

import re
from typing import Any

def normalize_question(value: str) -> str:
    """Normalize captured question text for literal lookup."""
    return re.sub(r"\s+", " ", value or "").strip(" *✱:").casefold()

# Do not replace this reviewed literal with runtime planner inference.
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('heldout-01', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional unlabeled field'},
 ('heldout-01', 'alternative email'): {'blank': True,
                                       'category': 'expected',
                                       'source': 'reviewed: optional field remains empty'},
 ('heldout-01', 'attach'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-01', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-01', 'education'): {'by_label': {'end date year': {'answer': '2027',
                                                              'category': 'expected',
                                                              'source': 'education[0].end_date'}},
                               'category': 'drafted',
                               'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                         'standing essay'},
 ('heldout-01', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-01', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-01', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('heldout-01', 'how has ai changed the way you approach your work?'): {'answer': 'I use AI assistants daily for '
                                                                                  'drafting code and tests, and I '
                                                                                  'check their output carefully; the '
                                                                                  'underrated benefit is faster first '
                                                                                  'drafts, and the main pain point is '
                                                                                  'confident but wrong answers.',
                                                                        'category': 'expected',
                                                                        'source': 'standing:essay_templates.ai_use'},
 ('heldout-01', 'how will your personal experience make an impact at duolingo?'): {'category': 'drafted',
                                                                                   'source': 'reviewed: required '
                                                                                             'answer is not a verified '
                                                                                             'applicant fact or unique '
                                                                                             'standing essay'},
 ('heldout-01', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-01', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-01', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-01', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-01', 'undergraduate gpa'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-01', 'website/portfolio link'): {'answer': 'https://example.test/',
                                            'category': 'expected',
                                            'source': 'links.website'},
 ('heldout-01', 'why are you interested in duolingo?'): {'answer': 'I want to join Duolingo as a AI Research Engineer, '
                                                                   'New PhD Graduate because the team builds products '
                                                                   'I use and admire, and my work at Example Labs '
                                                                   'shipping reliable Python services has prepared me '
                                                                   'to contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:essay_templates.why_company'},
 ('heldout-02', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional unlabeled field'},
 ('heldout-02', 'alternate email'): {'blank': True,
                                     'category': 'expected',
                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-02', 'attach'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-02', 'do you have a duolingo account? if yes, what is your username?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-02', 'education'): {'by_label': {'end date year': {'answer': '2027',
                                                              'category': 'expected',
                                                              'source': 'education[0].end_date'}},
                               'category': 'drafted',
                               'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                         'standing essay'},
 ('heldout-02', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-02', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-02', "how do you pronounce your name? (e.g., 'an-na' or 'ah-na')"): {'category': 'drafted',
                                                                                'source': 'reviewed: required answer '
                                                                                          'is not a verified applicant '
                                                                                          'fact or unique standing '
                                                                                          'essay'},
 ('heldout-02', 'how will your personal experiences make an impact at duolingo?'): {'category': 'drafted',
                                                                                    'source': 'reviewed: required '
                                                                                              'answer is not a '
                                                                                              'verified applicant fact '
                                                                                              'or unique standing '
                                                                                              'essay'},
 ('heldout-02', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-02', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-02', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-02', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-02', 'undergraduate gpa'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-02', 'website'): {'answer': 'https://example.test/', 'category': 'expected', 'source': 'links.website'},
 ('heldout-02', 'why are you interested in duolingo?'): {'answer': 'I want to join Duolingo as a Data Scientist, '
                                                                   'Intern because the team builds products I use and '
                                                                   'admire, and my work at Example Labs shipping '
                                                                   'reliable Python services has prepared me to '
                                                                   'contribute from the first week.',
                                                         'category': 'expected',
                                                         'source': 'standing:essay_templates.why_company'},
 ('heldout-03', 'are you currently enrolled in a phd program and pursuing a phd degree?'): {'category': 'drafted',
                                                                                            'members': {'no': 'unselected',
                                                                                                        'yes': 'unselected'},
                                                                                            'source': 'reviewed: group '
                                                                                                      'requires an '
                                                                                                      'answer not '
                                                                                                      'settled by a '
                                                                                                      'verified fact'},
 ('heldout-03', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-03', 'can you perform these essential functions of the job with reasonable accommodation?'): {'category': 'drafted',
                                                                                                         'members': {'no': 'unselected',
                                                                                                                     'yes': 'unselected'},
                                                                                                         'source': 'reviewed: '
                                                                                                                   'group '
                                                                                                                   'requires '
                                                                                                                   'an '
                                                                                                                   'answer '
                                                                                                                   'not '
                                                                                                                   'settled '
                                                                                                                   'by '
                                                                                                                   'a '
                                                                                                                   'verified '
                                                                                                                   'fact'},
 ('heldout-03', 'company name'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-03', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-03', 'current role'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-03', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'end date month'): {'category': 'drafted',
                                    'members': {'april': 'unselected',
                                                'august': 'unselected',
                                                'december': 'unselected',
                                                'february': 'unselected',
                                                'january': 'unselected',
                                                'july': 'unselected',
                                                'june': 'unselected',
                                                'march': 'unselected',
                                                'may': 'unselected',
                                                'november': 'unselected',
                                                'october': 'unselected',
                                                'september': 'unselected'},
                                    'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-03', 'end date year'): {'answer': '2027',
                                   'category': 'expected',
                                   'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-03', 'have you been employed by lyft, or any subsidiary, affiliate, or business unit of lyft, in the past (whether on a full-time or part-time basis)?'): {'category': 'drafted',
                                                                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                                                                  'yes': 'unselected'},
                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                'group '
                                                                                                                                                                                'requires '
                                                                                                                                                                                'an '
                                                                                                                                                                                'answer '
                                                                                                                                                                                'not '
                                                                                                                                                                                'settled '
                                                                                                                                                                                'by '
                                                                                                                                                                                'a '
                                                                                                                                                                                'verified '
                                                                                                                                                                                'fact'},
 ('heldout-03', 'i certify that the facts set forth in this application for employment are true and complete to the best of my knowledge. i understand that if i am employed, false statements, omissions or misrepresentations may result in my dismissal. i authorize the employer to make an investigation of any of the facts set forth in this application and release the employer from any liability. the employer may contact any provided references.'): {'category': 'drafted',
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
 ('heldout-03', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'location (city)'): {'answer': 'San Francisco, California',
                                     'category': 'expected',
                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'may we contact your current employer?'): {'category': 'drafted',
                                                           'members': {'no': 'unselected', 'yes': 'unselected'},
                                                           'source': 'reviewed: group requires an answer not settled '
                                                                     'by a verified fact'},
 ('heldout-03', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-03', 'please describe any need for a reasonable accommodation for this hiring process (no documentation required).'): {'blank': True,
                                                                                                                                  'category': 'expected',
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'optional '
                                                                                                                                            'field '
                                                                                                                                            'remains '
                                                                                                                                            'empty'},
 ('heldout-03', 'please enter your relevant employment and military service above using the + add another employment link.'): {'category': 'drafted',
                                                                                                                               'members': {'thank you': 'unselected'},
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'required '
                                                                                                                                         'answer '
                                                                                                                                         'is '
                                                                                                                                         'not '
                                                                                                                                         'a '
                                                                                                                                         'verified '
                                                                                                                                         'applicant '
                                                                                                                                         'fact'},
 ('heldout-03', 'please review the linked document'): {'category': 'drafted',
                                                       'members': {'i acknowledge that i have read and understood the terms of the lyft candidate privacy notice.': 'unselected'},
                                                       'source': 'reviewed: required answer is not a verified '
                                                                 'applicant fact'},
 ('heldout-03', 'please share your gender pronouns.'): {'blank': True,
                                                        'category': 'expected',
                                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-03', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-03', 'start date month'): {'category': 'drafted',
                                      'members': {'april': 'unselected',
                                                  'august': 'unselected',
                                                  'december': 'unselected',
                                                  'february': 'unselected',
                                                  'january': 'unselected',
                                                  'july': 'unselected',
                                                  'june': 'unselected',
                                                  'march': 'unselected',
                                                  'may': 'unselected',
                                                  'november': 'unselected',
                                                  'october': 'unselected',
                                                  'september': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-03', 'start date year'): {'blank': True,
                                     'category': 'expected',
                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-03', 'this position is based in san francisco, california, united states. do you currently reside in commutable proximity to a lyft office located in san francisco or are you open to relocating?'): {'category': 'drafted',
                                                                                                                                                                                                                  'members': {'i already reside near a lyft office and i am able to work at a lyft on-site office.': 'unselected',
                                                                                                                                                                                                                              'i am not willing to relocate before starting employment.': 'unselected',
                                                                                                                                                                                                                              'i am willing to relocate before starting employment.': 'unselected'},
                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                            'required '
                                                                                                                                                                                                                            'answer '
                                                                                                                                                                                                                            'is '
                                                                                                                                                                                                                            'not '
                                                                                                                                                                                                                            'a '
                                                                                                                                                                                                                            'verified '
                                                                                                                                                                                                                            'applicant '
                                                                                                                                                                                                                            'fact'},
 ('heldout-03', 'title'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-03', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-03', 'what is your graduation month and year?'): {'category': 'drafted',
                                                             'members': {'december 2027': 'unselected',
                                                                         'other': 'unselected',
                                                                         'summer 2028': 'unselected'},
                                                             'source': 'reviewed: required answer is not a verified '
                                                                       'applicant fact'},
 ('heldout-03', 'work authorization'): {'category': 'drafted',
                                        'members': {'i am authorized to work for any employer in the country in which this position is based.': 'unselected',
                                                    "i require/will require lyft's sponsorship to obtain work authorization in the country in which this position is based (e.g. h-1b, tn, etc.)": 'unselected',
                                                    'my status to work in the country in which this position is based is unknown.': 'unselected'},
                                        'source': 'reviewed: required answer is not a verified applicant fact'},
 ('heldout-03', 'zip / postal code'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-04', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-04', 'can you perform these essential functions of the job with reasonable accommodation?'): {'category': 'drafted',
                                                                                                         'members': {'no': 'unselected',
                                                                                                                     'yes': 'unselected'},
                                                                                                         'source': 'reviewed: '
                                                                                                                   'group '
                                                                                                                   'requires '
                                                                                                                   'an '
                                                                                                                   'answer '
                                                                                                                   'not '
                                                                                                                   'settled '
                                                                                                                   'by '
                                                                                                                   'a '
                                                                                                                   'verified '
                                                                                                                   'fact'},
 ('heldout-04', 'company name'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-04', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-04', 'current role'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-04', 'current university'): {'category': 'drafted',
                                        'source': 'reviewed: required answer is not a verified applicant fact or '
                                                  'unique standing essay'},
 ('heldout-04', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'end date month'): {'category': 'drafted',
                                    'members': {'april': 'unselected',
                                                'august': 'unselected',
                                                'december': 'unselected',
                                                'february': 'unselected',
                                                'january': 'unselected',
                                                'july': 'unselected',
                                                'june': 'unselected',
                                                'march': 'unselected',
                                                'may': 'unselected',
                                                'november': 'unselected',
                                                'october': 'unselected',
                                                'september': 'unselected'},
                                    'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-04', 'end date year'): {'answer': '2027',
                                   'category': 'expected',
                                   'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-04', 'have you been employed by lyft, or any subsidiary, affiliate, or business unit of lyft, in the past (whether on a full-time or part-time basis)?'): {'category': 'drafted',
                                                                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                                                                  'yes': 'unselected'},
                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                'group '
                                                                                                                                                                                'requires '
                                                                                                                                                                                'an '
                                                                                                                                                                                'answer '
                                                                                                                                                                                'not '
                                                                                                                                                                                'settled '
                                                                                                                                                                                'by '
                                                                                                                                                                                'a '
                                                                                                                                                                                'verified '
                                                                                                                                                                                'fact'},
 ('heldout-04', 'i certify that the facts set forth in this application for employment are true and complete to the best of my knowledge. i understand that if i am employed, false statements, omissions or misrepresentations may result in my dismissal. i authorize the employer to make an investigation of any of the facts set forth in this application and release the employer from any liability. the employer may contact any provided references.'): {'category': 'drafted',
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
 ('heldout-04', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'location (city)'): {'answer': 'San Francisco, California',
                                     'category': 'expected',
                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'may we contact your current employer?'): {'category': 'drafted',
                                                           'members': {'no': 'unselected', 'yes': 'unselected'},
                                                           'source': 'reviewed: group requires an answer not settled '
                                                                     'by a verified fact'},
 ('heldout-04', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-04', 'please describe any need for a reasonable accommodation for this hiring process (no documentation required).'): {'blank': True,
                                                                                                                                  'category': 'expected',
                                                                                                                                  'source': 'reviewed: '
                                                                                                                                            'optional '
                                                                                                                                            'field '
                                                                                                                                            'remains '
                                                                                                                                            'empty'},
 ('heldout-04', 'please enter your relevant employment and military service above using the + add another employment link.'): {'category': 'drafted',
                                                                                                                               'members': {'thank you': 'unselected'},
                                                                                                                               'source': 'reviewed: '
                                                                                                                                         'required '
                                                                                                                                         'answer '
                                                                                                                                         'is '
                                                                                                                                         'not '
                                                                                                                                         'a '
                                                                                                                                         'verified '
                                                                                                                                         'applicant '
                                                                                                                                         'fact'},
 ('heldout-04', 'please review the linked document'): {'category': 'drafted',
                                                       'members': {'i acknowledge that i have read and understood the terms of the lyft candidate privacy notice.': 'unselected'},
                                                       'source': 'reviewed: required answer is not a verified '
                                                                 'applicant fact'},
 ('heldout-04', 'please share your gender pronouns.'): {'blank': True,
                                                        'category': 'expected',
                                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-04', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-04', 'start date month'): {'category': 'drafted',
                                      'members': {'april': 'unselected',
                                                  'august': 'unselected',
                                                  'december': 'unselected',
                                                  'february': 'unselected',
                                                  'january': 'unselected',
                                                  'july': 'unselected',
                                                  'june': 'unselected',
                                                  'march': 'unselected',
                                                  'may': 'unselected',
                                                  'november': 'unselected',
                                                  'october': 'unselected',
                                                  'september': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-04', 'start date year'): {'blank': True,
                                     'category': 'expected',
                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-04', 'this position is based in san francisco, california. do you currently reside in commutable proximity to a lyft office located in san francisco or are you open to relocating?'): {'category': 'drafted',
                                                                                                                                                                                                   'members': {'i already reside near a lyft office and i am able to work at a lyft on-site office.': 'unselected',
                                                                                                                                                                                                               'i am not willing to relocate before starting employment.': 'unselected',
                                                                                                                                                                                                               'i am willing to relocate before starting employment.': 'unselected'},
                                                                                                                                                                                                   'source': 'reviewed: '
                                                                                                                                                                                                             'required '
                                                                                                                                                                                                             'answer '
                                                                                                                                                                                                             'is '
                                                                                                                                                                                                             'not '
                                                                                                                                                                                                             'a '
                                                                                                                                                                                                             'verified '
                                                                                                                                                                                                             'applicant '
                                                                                                                                                                                                             'fact'},
 ('heldout-04', 'title'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-04', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-04', 'what is your anticipated graduation month and year?'): {'category': 'drafted',
                                                                         'members': {'december 2027': 'unselected',
                                                                                     'other': 'unselected',
                                                                                     'summer 2028': 'unselected'},
                                                                         'source': 'reviewed: required answer is not a '
                                                                                   'verified applicant fact'},
 ('heldout-04', 'which of these three tracks (machine learning, inference, optimization) are you strongest in?'): {'category': 'drafted',
                                                                                                                   'members': {'inference': 'unselected',
                                                                                                                               'machine learning': 'unselected',
                                                                                                                               'optimization': 'unselected'},
                                                                                                                   'source': 'reviewed: '
                                                                                                                             'required '
                                                                                                                             'answer '
                                                                                                                             'is '
                                                                                                                             'not '
                                                                                                                             'a '
                                                                                                                             'verified '
                                                                                                                             'applicant '
                                                                                                                             'fact'},
 ('heldout-04', 'work authorization'): {'category': 'drafted',
                                        'members': {'i am authorized to work for any employer in the country in which this position is based.': 'unselected',
                                                    "i require/will require lyft's sponsorship to obtain work authorization in the country in which this position is based (e.g. h-1b, tn, etc.)": 'unselected',
                                                    'my status to work in the country in which this position is based is unknown.': 'unselected'},
                                        'source': 'reviewed: required answer is not a verified applicant fact'},
 ('heldout-04', 'zip / postal code'): {'category': 'drafted',
                                       'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                 'standing essay'},
 ('heldout-05', 'ai policy for interviewers'): {'category': 'drafted',
                                                'members': {'no': 'unselected', 'yes': 'unselected'},
                                                'source': 'reviewed: group requires an answer not settled by a '
                                                          'verified fact'},
 ('heldout-05', "are you currently enrolled in an accredited 4-year bachelor's degree program or have graduated within the past 2 years?"): {'category': 'drafted',
                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                         'yes': 'unselected'},
                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                       'group '
                                                                                                                                                       'requires '
                                                                                                                                                       'an '
                                                                                                                                                       'answer '
                                                                                                                                                       'not '
                                                                                                                                                       'settled '
                                                                                                                                                       'by '
                                                                                                                                                       'a '
                                                                                                                                                       'verified '
                                                                                                                                                       'fact'},
 ('heldout-05', 'are you currently legally authorized to work in the country in which this job is based (e.g. you are a citizen, you have a visa, etc.)?'): {'answer': 'Yes',
                                                                                                                                                             'category': 'expected',
                                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                                         'yes': 'selected'},
                                                                                                                                                             'source': 'reviewed '
                                                                                                                                                                       'from '
                                                                                                                                                                       'captured '
                                                                                                                                                                       'question/options '
                                                                                                                                                                       'and '
                                                                                                                                                                       'synthetic '
                                                                                                                                                                       'profile'},
 ('heldout-05', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-05', 'at samsara, we encourage employees to bring their whole selves to work (this includes applicants too!) feel free to share your preferred name and pronouns (she/her, they/them, he/him, ze/zir etc.).'): {'blank': True,
                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                                     'field '
                                                                                                                                                                                                                                     'remains '
                                                                                                                                                                                                                                     'empty'},
 ('heldout-05', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-05', 'cover letter'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-05', 'do you have 6 months of sales experience and/or sales prospecting ability? this can be sales related coursework, sales competitions, etc.'): {'category': 'drafted',
                                                                                                                                                               'members': {'no': 'unselected',
                                                                                                                                                                           'yes': 'unselected'},
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'group '
                                                                                                                                                                         'requires '
                                                                                                                                                                         'an '
                                                                                                                                                                         'answer '
                                                                                                                                                                         'not '
                                                                                                                                                                         'settled '
                                                                                                                                                                         'by '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
                                                                                                                                                                         'fact'},
 ('heldout-05', 'do you have a physical or mental disability, impairment, or condition that substantially limits major life activity?'): {'category': 'drafted',
                                                                                                                                          'members': {"i don't wish to answer": 'unselected',
                                                                                                                                                      'i prefer to self describe': 'unselected',
                                                                                                                                                      'no, i don’t have a disability': 'unselected',
                                                                                                                                                      'yes, i have a disability (or previously had a disability)': 'unselected'},
                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                    'required '
                                                                                                                                                    'answer '
                                                                                                                                                    'is '
                                                                                                                                                    'not '
                                                                                                                                                    'a '
                                                                                                                                                    'verified '
                                                                                                                                                    'applicant '
                                                                                                                                                    'fact'},
 ('heldout-05', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-05', 'have you previously worked at samsara?'): {'answer': 'No',
                                                            'category': 'expected',
                                                            'members': {'no': 'selected',
                                                                        'yes, as a contractor': 'unselected',
                                                                        'yes, as a full-time employee': 'unselected'},
                                                            'source': 'reviewed from captured question/options and '
                                                                      'synthetic profile'},
 ('heldout-05', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                              'category': 'expected',
                                                              'members': {'builtin': 'unselected',
                                                                          'company alumni job board or linkedin group': 'unselected',
                                                                          'direct email / call/ text from a recruiter or hiring manager': 'unselected',
                                                                          'hardware fyi': 'unselected',
                                                                          'indeed / glassdoor': 'unselected',
                                                                          'industry conference or event': 'unselected',
                                                                          'instahyre': 'unselected',
                                                                          'just join it': 'unselected',
                                                                          'linkedin inmail / message from a recruiter or hiring manager': 'unselected',
                                                                          'linkedin jobs': 'unselected',
                                                                          'linkedin post': 'unselected',
                                                                          'naukri': 'unselected',
                                                                          'reddit ad': 'unselected',
                                                                          'repvue': 'unselected',
                                                                          'samsara careers site': 'unselected',
                                                                          'samsara hosted event': 'unselected',
                                                                          'school alumni job board or linkedin group': 'unselected',
                                                                          'university / campus recruiting': 'unselected',
                                                                          'wellfound': 'unselected',
                                                                          'women in sales club': 'unselected'},
                                                              'source': 'screening.referral_source'},
 ('heldout-05', 'how do you identify? (gender identity)'): {'category': 'drafted',
                                                            'members': {'agender': 'unselected',
                                                                        'cis-man': 'unselected',
                                                                        'cis-woman': 'unselected',
                                                                        'gender fluid': 'unselected',
                                                                        'genderqueer': 'unselected',
                                                                        "i don't wish to answer": 'unselected',
                                                                        'i prefer to self describe': 'unselected',
                                                                        'man': 'unselected',
                                                                        'non-binary': 'unselected',
                                                                        'trans non-binary': 'unselected',
                                                                        'transgender': 'unselected',
                                                                        'woman': 'unselected'},
                                                            'source': 'reviewed: required answer is not a verified '
                                                                      'applicant fact'},
 ('heldout-05', 'how do you identify? (race/ethnicity)'): {'category': 'drafted',
                                                           'members': {'black / of african descent': 'unselected',
                                                                       'east asian (inclusive of chinese, japanese, korean, mongolian, tibetan, and taiwanese)': 'unselected',
                                                                       "i don't wish to answer": 'unselected',
                                                                       'i prefer to self describe': 'unselected',
                                                                       'latinx / hispanic': 'unselected',
                                                                       'middle eastern': 'unselected',
                                                                       'native american or alaska native': 'unselected',
                                                                       'pacific islander or native hawaiian': 'unselected',
                                                                       'south asian (inclusive of bangladeshi, bhutanese, indian, nepali, pakistani, and sri lankan)': 'unselected',
                                                                       'southeast asian (inclusive of burmese, cambodian, filipino, hmong, indonesian, laotian, malaysian, mien, singaporean, thai, and vietnamese)': 'unselected',
                                                                       'two or more races': 'unselected',
                                                                       'white': 'unselected'},
                                                           'source': 'reviewed: required answer is not a verified '
                                                                     'applicant fact'},
 ('heldout-05', 'i understand that this role is in atlanta, ga and i am willing to participate in a hybrid model.'): {'category': 'drafted',
                                                                                                                      'members': {'no': 'unselected',
                                                                                                                                  'yes': 'unselected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'group '
                                                                                                                                'requires '
                                                                                                                                'an '
                                                                                                                                'answer '
                                                                                                                                'not '
                                                                                                                                'settled '
                                                                                                                                'by '
                                                                                                                                'a '
                                                                                                                                'verified '
                                                                                                                                'fact'},
 ('heldout-05', 'if you are based in the us, what is your veteran status?'): {'category': 'drafted',
                                                                              'members': {'i am a protected veteran': 'unselected',
                                                                                          'i am not a protected veteran': 'unselected',
                                                                                          "i don't wish to answer": 'unselected',
                                                                                          'i prefer to self describe': 'unselected'},
                                                                              'source': 'reviewed: required answer is '
                                                                                        'not a verified applicant '
                                                                                        'fact'},
 ('heldout-05', "if you selected 'other' for where you learned about samsara, please share additional details."): {'blank': True,
                                                                                                                   'category': 'expected',
                                                                                                                   'source': 'reviewed: '
                                                                                                                             'optional '
                                                                                                                             'field '
                                                                                                                             'remains '
                                                                                                                             'empty'},
 ('heldout-05', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'linkedin profile'): {'by_label': {'control 23': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                  'category': 'expected',
                                                                  'source': 'profile:synthetic-applicant-v2'},
                                                   'control 24': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                  'category': 'expected',
                                                                  'source': 'profile:synthetic-applicant-v2'}},
                                      'category': 'drafted',
                                      'source': 'reviewed: repeated heading'},
 ('heldout-05', 'location (city)'): {'answer': 'San Francisco, California',
                                     'category': 'expected',
                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'most recent employer'): {'category': 'drafted',
                                          'source': 'reviewed: required answer is not a verified applicant fact or '
                                                    'unique standing essay'},
 ('heldout-05', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-05', 'preferred last name'): {'category': 'drafted',
                                         'source': 'reviewed: required answer is not a verified applicant fact or '
                                                   'unique standing essay'},
 ('heldout-05', 'processing of personal data'): {'category': 'drafted',
                                                 'members': {'acknowledge/confirm': 'unselected'},
                                                 'source': 'reviewed: required answer is not a verified applicant '
                                                           'fact'},
 ('heldout-05', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-05', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-05', 'what is the zip code of your primary residence?'): {'category': 'drafted',
                                                                     'source': 'reviewed: required answer is not a '
                                                                               'verified applicant fact or unique '
                                                                               'standing essay'},
 ('heldout-05', 'where have you learned about samsara? select all that apply.'): {'category': 'drafted',
                                                                                  'source': 'reviewed: required answer '
                                                                                            'is not a verified '
                                                                                            'applicant fact or unique '
                                                                                            'standing essay'},
 ('heldout-05', 'will you now or in the future require samsara to commence (“sponsor”) an immigration case in order to employ you?'): {'answer': 'No',
                                                                                                                                       'category': 'expected',
                                                                                                                                       'members': {'no': 'selected',
                                                                                                                                                   'yes': 'unselected'},
                                                                                                                                       'source': 'reviewed '
                                                                                                                                                 'from '
                                                                                                                                                 'captured '
                                                                                                                                                 'question/options '
                                                                                                                                                 'and '
                                                                                                                                                 'synthetic '
                                                                                                                                                 'profile'},
 ('heldout-06', 'ai policy for interviewers'): {'category': 'drafted',
                                                'members': {'no': 'unselected', 'yes': 'unselected'},
                                                'source': 'reviewed: group requires an answer not settled by a '
                                                          'verified fact'},
 ('heldout-06', "are you currently enrolled in an accredited 4-year bachelor's degree program or have graduated within the past 2 years?"): {'category': 'drafted',
                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                         'yes': 'unselected'},
                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                       'group '
                                                                                                                                                       'requires '
                                                                                                                                                       'an '
                                                                                                                                                       'answer '
                                                                                                                                                       'not '
                                                                                                                                                       'settled '
                                                                                                                                                       'by '
                                                                                                                                                       'a '
                                                                                                                                                       'verified '
                                                                                                                                                       'fact'},
 ('heldout-06', 'are you currently legally authorized to work in the country in which this job is based (e.g. you are a citizen, you have a visa, etc.)?'): {'answer': 'Yes',
                                                                                                                                                             'category': 'expected',
                                                                                                                                                             'members': {'no': 'unselected',
                                                                                                                                                                         'yes': 'selected'},
                                                                                                                                                             'source': 'reviewed '
                                                                                                                                                                       'from '
                                                                                                                                                                       'captured '
                                                                                                                                                                       'question/options '
                                                                                                                                                                       'and '
                                                                                                                                                                       'synthetic '
                                                                                                                                                                       'profile'},
 ('heldout-06', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-06', 'at samsara, we encourage employees to bring their whole selves to work (this includes applicants too!) feel free to share your preferred name and pronouns (she/her, they/them, he/him, ze/zir etc.).'): {'blank': True,
                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                                     'field '
                                                                                                                                                                                                                                     'remains '
                                                                                                                                                                                                                                     'empty'},
 ('heldout-06', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-06', 'cover letter'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-06', 'do you have 6 months of sales experience and/or sales prospecting ability? this can be sales related coursework, sales competitions, etc.'): {'category': 'drafted',
                                                                                                                                                               'members': {'no': 'unselected',
                                                                                                                                                                           'yes': 'unselected'},
                                                                                                                                                               'source': 'reviewed: '
                                                                                                                                                                         'group '
                                                                                                                                                                         'requires '
                                                                                                                                                                         'an '
                                                                                                                                                                         'answer '
                                                                                                                                                                         'not '
                                                                                                                                                                         'settled '
                                                                                                                                                                         'by '
                                                                                                                                                                         'a '
                                                                                                                                                                         'verified '
                                                                                                                                                                         'fact'},
 ('heldout-06', 'do you have a physical or mental disability, impairment, or condition that substantially limits major life activity?'): {'category': 'drafted',
                                                                                                                                          'members': {"i don't wish to answer": 'unselected',
                                                                                                                                                      'i prefer to self describe': 'unselected',
                                                                                                                                                      'no, i don’t have a disability': 'unselected',
                                                                                                                                                      'yes, i have a disability (or previously had a disability)': 'unselected'},
                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                    'required '
                                                                                                                                                    'answer '
                                                                                                                                                    'is '
                                                                                                                                                    'not '
                                                                                                                                                    'a '
                                                                                                                                                    'verified '
                                                                                                                                                    'applicant '
                                                                                                                                                    'fact'},
 ('heldout-06', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-06', 'have you previously worked at samsara?'): {'answer': 'No',
                                                            'category': 'expected',
                                                            'members': {'no': 'selected',
                                                                        'yes, as a contractor': 'unselected',
                                                                        'yes, as a full-time employee': 'unselected'},
                                                            'source': 'reviewed from captured question/options and '
                                                                      'synthetic profile'},
 ('heldout-06', 'how did you hear about this opportunity?'): {'answer': 'LinkedIn',
                                                              'category': 'expected',
                                                              'members': {'builtin': 'unselected',
                                                                          'company alumni job board or linkedin group': 'unselected',
                                                                          'direct email / call/ text from a recruiter or hiring manager': 'unselected',
                                                                          'hardware fyi': 'unselected',
                                                                          'indeed / glassdoor': 'unselected',
                                                                          'industry conference or event': 'unselected',
                                                                          'instahyre': 'unselected',
                                                                          'just join it': 'unselected',
                                                                          'linkedin inmail / message from a recruiter or hiring manager': 'unselected',
                                                                          'linkedin jobs': 'unselected',
                                                                          'linkedin post': 'unselected',
                                                                          'naukri': 'unselected',
                                                                          'reddit ad': 'unselected',
                                                                          'repvue': 'unselected',
                                                                          'samsara careers site': 'unselected',
                                                                          'samsara hosted event': 'unselected',
                                                                          'school alumni job board or linkedin group': 'unselected',
                                                                          'university / campus recruiting': 'unselected',
                                                                          'wellfound': 'unselected',
                                                                          'women in sales club': 'unselected'},
                                                              'source': 'screening.referral_source'},
 ('heldout-06', 'how do you identify? (gender identity)'): {'category': 'drafted',
                                                            'members': {'agender': 'unselected',
                                                                        'cis-man': 'unselected',
                                                                        'cis-woman': 'unselected',
                                                                        'gender fluid': 'unselected',
                                                                        'genderqueer': 'unselected',
                                                                        "i don't wish to answer": 'unselected',
                                                                        'i prefer to self describe': 'unselected',
                                                                        'man': 'unselected',
                                                                        'non-binary': 'unselected',
                                                                        'trans non-binary': 'unselected',
                                                                        'transgender': 'unselected',
                                                                        'woman': 'unselected'},
                                                            'source': 'reviewed: required answer is not a verified '
                                                                      'applicant fact'},
 ('heldout-06', 'how do you identify? (race/ethnicity)'): {'category': 'drafted',
                                                           'members': {'black / of african descent': 'unselected',
                                                                       'east asian (inclusive of chinese, japanese, korean, mongolian, tibetan, and taiwanese)': 'unselected',
                                                                       "i don't wish to answer": 'unselected',
                                                                       'i prefer to self describe': 'unselected',
                                                                       'latinx / hispanic': 'unselected',
                                                                       'middle eastern': 'unselected',
                                                                       'native american or alaska native': 'unselected',
                                                                       'pacific islander or native hawaiian': 'unselected',
                                                                       'south asian (inclusive of bangladeshi, bhutanese, indian, nepali, pakistani, and sri lankan)': 'unselected',
                                                                       'southeast asian (inclusive of burmese, cambodian, filipino, hmong, indonesian, laotian, malaysian, mien, singaporean, thai, and vietnamese)': 'unselected',
                                                                       'two or more races': 'unselected',
                                                                       'white': 'unselected'},
                                                           'source': 'reviewed: required answer is not a verified '
                                                                     'applicant fact'},
 ('heldout-06', 'i understand that this role is in phoenix, arizona and i am willing to participate in a hybrid model.'): {'category': 'drafted',
                                                                                                                           'members': {'no': 'unselected',
                                                                                                                                       'yes': 'unselected'},
                                                                                                                           'source': 'reviewed: '
                                                                                                                                     'group '
                                                                                                                                     'requires '
                                                                                                                                     'an '
                                                                                                                                     'answer '
                                                                                                                                     'not '
                                                                                                                                     'settled '
                                                                                                                                     'by '
                                                                                                                                     'a '
                                                                                                                                     'verified '
                                                                                                                                     'fact'},
 ('heldout-06', 'if you are based in the us, what is your veteran status?'): {'category': 'drafted',
                                                                              'members': {'i am a protected veteran': 'unselected',
                                                                                          'i am not a protected veteran': 'unselected',
                                                                                          "i don't wish to answer": 'unselected',
                                                                                          'i prefer to self describe': 'unselected'},
                                                                              'source': 'reviewed: required answer is '
                                                                                        'not a verified applicant '
                                                                                        'fact'},
 ('heldout-06', "if you selected 'other' for where you learned about samsara, please share additional details."): {'blank': True,
                                                                                                                   'category': 'expected',
                                                                                                                   'source': 'reviewed: '
                                                                                                                             'optional '
                                                                                                                             'field '
                                                                                                                             'remains '
                                                                                                                             'empty'},
 ('heldout-06', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'linkedin profile'): {'by_label': {'control 23': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                  'category': 'expected',
                                                                  'source': 'profile:synthetic-applicant-v2'},
                                                   'control 24': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                                  'category': 'expected',
                                                                  'source': 'profile:synthetic-applicant-v2'}},
                                      'category': 'drafted',
                                      'source': 'reviewed: repeated heading'},
 ('heldout-06', 'location (city)'): {'answer': 'San Francisco, California',
                                     'category': 'expected',
                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'most recent employer'): {'category': 'drafted',
                                          'source': 'reviewed: required answer is not a verified applicant fact or '
                                                    'unique standing essay'},
 ('heldout-06', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-06', 'preferred last name'): {'category': 'drafted',
                                         'source': 'reviewed: required answer is not a verified applicant fact or '
                                                   'unique standing essay'},
 ('heldout-06', 'processing of personal data'): {'category': 'drafted',
                                                 'members': {'acknowledge/confirm': 'unselected'},
                                                 'source': 'reviewed: required answer is not a verified applicant '
                                                           'fact'},
 ('heldout-06', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-06', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-06', 'what is the zip code of your primary residence?'): {'category': 'drafted',
                                                                     'source': 'reviewed: required answer is not a '
                                                                               'verified applicant fact or unique '
                                                                               'standing essay'},
 ('heldout-06', 'where have you learned about samsara? select all that apply.'): {'category': 'drafted',
                                                                                  'source': 'reviewed: required answer '
                                                                                            'is not a verified '
                                                                                            'applicant fact or unique '
                                                                                            'standing essay'},
 ('heldout-06', 'will you now or in the future require samsara to commence (“sponsor”) an immigration case in order to employ you?'): {'answer': 'No',
                                                                                                                                       'category': 'expected',
                                                                                                                                       'members': {'no': 'selected',
                                                                                                                                                   'yes': 'unselected'},
                                                                                                                                       'source': 'reviewed '
                                                                                                                                                 'from '
                                                                                                                                                 'captured '
                                                                                                                                                 'question/options '
                                                                                                                                                 'and '
                                                                                                                                                 'synthetic '
                                                                                                                                                 'profile'},
 ('heldout-07', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-07', 'are you legally authorized to work in the country in which you are applying?'): {'answer': 'Yes',
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'unselected',
                                                                                                              'yes': 'selected'},
                                                                                                  'source': 'reviewed '
                                                                                                            'from '
                                                                                                            'captured '
                                                                                                            'question/options '
                                                                                                            'and '
                                                                                                            'synthetic '
                                                                                                            'profile'},
 ('heldout-07', 'bellevue, wa'): {'by_label': {'control 27': {'category': 'drafted',
                                                              'members': {'bellevue, wa': 'unselected',
                                                                          'mountain view, ca': 'unselected',
                                                                          'san francisco, ca': 'unselected',
                                                                          'vancouver, canada': 'unselected'},
                                                              'source': 'reviewed: group requires an answer not '
                                                                        'settled by a verified fact'},
                                               'control 28': {'category': 'drafted',
                                                              'members': {'bellevue, wa': 'unselected',
                                                                          'mountain view, ca': 'unselected',
                                                                          'san francisco, ca': 'unselected',
                                                                          'vancouver, canada': 'unselected'},
                                                              'source': 'reviewed: group requires an answer not '
                                                                        'settled by a verified fact'}},
                                  'category': 'drafted',
                                  'source': 'reviewed: repeated heading'},
 ('heldout-07', 'citizen or permanent resident of cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                        'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                    'none of the above': 'unselected',
                                                                                                    'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                    'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                        'source': 'reviewed: group '
                                                                                                  'requires an answer '
                                                                                                  'not settled by a '
                                                                                                  'verified fact'},
 ('heldout-07', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-07', 'cover letter'): {'blank': True,
                                  'category': 'expected',
                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-07', 'degree'): {'answer': 'Bachelor of Science', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-07', 'do you currently or have you previously worked for databricks in the past?'): {'answer': 'No',
                                                                                                'category': 'expected',
                                                                                                'members': {'no': 'selected',
                                                                                                            'yes - i currently work at databricks': 'unselected',
                                                                                                            'yes - previous contractor': 'unselected',
                                                                                                            'yes - previous full-time employee': 'unselected',
                                                                                                            'yes - previous intern': 'unselected'},
                                                                                                'source': 'reviewed '
                                                                                                          'from '
                                                                                                          'captured '
                                                                                                          'question/options '
                                                                                                          'and '
                                                                                                          'synthetic '
                                                                                                          'profile'},
 ('heldout-07', 'do you now or will you in the future need sponsorship for employment visa status in the country in which you are applying?'): {'answer': 'No',
                                                                                                                                                'category': 'expected',
                                                                                                                                                'members': {'no': 'selected',
                                                                                                                                                            'yes': 'unselected'},
                                                                                                                                                'source': 'reviewed '
                                                                                                                                                          'from '
                                                                                                                                                          'captured '
                                                                                                                                                          'question/options '
                                                                                                                                                          'and '
                                                                                                                                                          'synthetic '
                                                                                                                                                          'profile'},
 ('heldout-07', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'end date month'): {'answer': 'May',
                                    'category': 'expected',
                                    'members': {'april': 'unselected',
                                                'august': 'unselected',
                                                'december': 'unselected',
                                                'february': 'unselected',
                                                'january': 'unselected',
                                                'july': 'unselected',
                                                'june': 'unselected',
                                                'march': 'unselected',
                                                'may': 'unselected',
                                                'november': 'unselected',
                                                'october': 'unselected',
                                                'september': 'unselected'},
                                    'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'end date year'): {'answer': '2027',
                                   'category': 'expected',
                                   'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-07', 'how did you hear about this job?'): {'answer': 'LinkedIn',
                                                      'category': 'expected',
                                                      'source': 'screening.referral_source'},
 ('heldout-07', 'individual granted asylum in the u.s.'): {'category': 'drafted',
                                                           'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                       'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                       'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                       'individual granted refugee status in the u.s.': 'unselected',
                                                                       'none of these apply to me': 'unselected',
                                                                       'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                       'u.s. citizen': 'unselected',
                                                                       'u.s. non-citizen national': 'unselected',
                                                                       'u.s. permanent resident (green card holder)': 'unselected'},
                                                           'source': 'reviewed: group requires an answer not settled '
                                                                     'by a verified fact'},
 ('heldout-07', 'individual granted citizenship in a country other than cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                                              'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                                          'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                          'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                          'individual granted refugee status in the u.s.': 'unselected',
                                                                                                                          'none of these apply to me': 'unselected',
                                                                                                                          'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                                          'u.s. citizen': 'unselected',
                                                                                                                          'u.s. non-citizen national': 'unselected',
                                                                                                                          'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'group '
                                                                                                                        'requires '
                                                                                                                        'an '
                                                                                                                        'answer '
                                                                                                                        'not '
                                                                                                                        'settled '
                                                                                                                        'by '
                                                                                                                        'a '
                                                                                                                        'verified '
                                                                                                                        'fact'},
 ('heldout-07', 'individual granted permanent residency in a country other than cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                                                      'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                                                  'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                  'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                  'individual granted refugee status in the u.s.': 'unselected',
                                                                                                                                  'none of these apply to me': 'unselected',
                                                                                                                                  'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                                                  'u.s. citizen': 'unselected',
                                                                                                                                  'u.s. non-citizen national': 'unselected',
                                                                                                                                  'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'group '
                                                                                                                                'requires '
                                                                                                                                'an '
                                                                                                                                'answer '
                                                                                                                                'not '
                                                                                                                                'settled '
                                                                                                                                'by '
                                                                                                                                'a '
                                                                                                                                'verified '
                                                                                                                                'fact'},
 ('heldout-07', 'individual granted refugee status in the u.s.'): {'category': 'drafted',
                                                                   'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                               'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                               'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                               'individual granted refugee status in the u.s.': 'unselected',
                                                                               'none of these apply to me': 'unselected',
                                                                               'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                               'u.s. citizen': 'unselected',
                                                                               'u.s. non-citizen national': 'unselected',
                                                                               'u.s. permanent resident (green card holder)': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'},
 ('heldout-07', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'mountain view, ca'): {'by_label': {'control 25': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'},
                                                    'control 26': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'}},
                                       'category': 'drafted',
                                       'source': 'reviewed: repeated heading'},
 ('heldout-07', 'none of the above'): {'category': 'drafted',
                                       'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                   'none of the above': 'unselected',
                                                   'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                   'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-07', 'none of these apply to me'): {'category': 'drafted',
                                               'members': {'individual granted asylum in the u.s.': 'unselected',
                                                           'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted refugee status in the u.s.': 'unselected',
                                                           'none of these apply to me': 'unselected',
                                                           'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                           'u.s. citizen': 'unselected',
                                                           'u.s. non-citizen national': 'unselected',
                                                           'u.s. permanent resident (green card holder)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-07', 'not applicable (i.e., i selected “none of the above” for the prior question)'): {'category': 'drafted',
                                                                                                  'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                              'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                              'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                              'individual granted refugee status in the u.s.': 'unselected',
                                                                                                              'none of these apply to me': 'unselected',
                                                                                                              'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                              'u.s. citizen': 'unselected',
                                                                                                              'u.s. non-citizen national': 'unselected',
                                                                                                              'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                  'source': 'reviewed: '
                                                                                                            'group '
                                                                                                            'requires '
                                                                                                            'an answer '
                                                                                                            'not '
                                                                                                            'settled '
                                                                                                            'by a '
                                                                                                            'verified '
                                                                                                            'fact'},
 ('heldout-07', 'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine'): {'category': 'drafted',
                                                                                                                                                          'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                                                      'none of the above': 'unselected',
                                                                                                                                                                      'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                                                                      'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                    'group '
                                                                                                                                                                    'requires '
                                                                                                                                                                    'an '
                                                                                                                                                                    'answer '
                                                                                                                                                                    'not '
                                                                                                                                                                    'settled '
                                                                                                                                                                    'by '
                                                                                                                                                                    'a '
                                                                                                                                                                    'verified '
                                                                                                                                                                    'fact'},
 ('heldout-07', 'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role'): {'category': 'drafted',
                                                                                                                  'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                              'none of the above': 'unselected',
                                                                                                                              'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                              'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'group '
                                                                                                                            'requires '
                                                                                                                            'an '
                                                                                                                            'answer '
                                                                                                                            'not '
                                                                                                                            'settled '
                                                                                                                            'by '
                                                                                                                            'a '
                                                                                                                            'verified '
                                                                                                                            'fact'},
 ('heldout-07', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'please provide a recent transcript of your graduate studies (if applicable)'): {'blank': True,
                                                                                                 'category': 'expected',
                                                                                                 'source': 'reviewed: '
                                                                                                           'optional '
                                                                                                           'field '
                                                                                                           'remains '
                                                                                                           'empty'},
 ('heldout-07', 'please provide a recent transcript of your undergraduate studies.'): {'category': 'drafted',
                                                                                       'source': 'reviewed: required '
                                                                                                 'answer is not a '
                                                                                                 'verified applicant '
                                                                                                 'fact or unique '
                                                                                                 'standing essay'},
 ('heldout-07', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-07', 'san francisco, ca'): {'by_label': {'control 26': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'},
                                                    'control 27': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'}},
                                       'category': 'drafted',
                                       'source': 'reviewed: repeated heading'},
 ('heldout-07', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'u.s. citizen'): {'category': 'drafted',
                                  'members': {'individual granted asylum in the u.s.': 'unselected',
                                              'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                              'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                              'individual granted refugee status in the u.s.': 'unselected',
                                              'none of these apply to me': 'unselected',
                                              'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                              'u.s. citizen': 'unselected',
                                              'u.s. non-citizen national': 'unselected',
                                              'u.s. permanent resident (green card holder)': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-07', 'u.s. non-citizen national'): {'category': 'drafted',
                                               'members': {'individual granted asylum in the u.s.': 'unselected',
                                                           'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted refugee status in the u.s.': 'unselected',
                                                           'none of these apply to me': 'unselected',
                                                           'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                           'u.s. citizen': 'unselected',
                                                           'u.s. non-citizen national': 'unselected',
                                                           'u.s. permanent resident (green card holder)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-07', 'u.s. permanent resident (green card holder)'): {'category': 'drafted',
                                                                 'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                             'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                             'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                             'individual granted refugee status in the u.s.': 'unselected',
                                                                             'none of these apply to me': 'unselected',
                                                                             'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                             'u.s. citizen': 'unselected',
                                                                             'u.s. non-citizen national': 'unselected',
                                                                             'u.s. permanent resident (green card holder)': 'unselected'},
                                                                 'source': 'reviewed: group requires an answer not '
                                                                           'settled by a verified fact'},
 ('heldout-07', 'vancouver, canada'): {'by_label': {'control 28': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'},
                                                    'control 29': {'category': 'drafted',
                                                                   'members': {'bellevue, wa': 'unselected',
                                                                               'mountain view, ca': 'unselected',
                                                                               'san francisco, ca': 'unselected',
                                                                               'vancouver, canada': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'}},
                                       'category': 'drafted',
                                       'source': 'reviewed: repeated heading'},
 ('heldout-07', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-07', 'website'): {'answer': 'https://example.test/',
                             'category': 'expected',
                             'source': 'profile:synthetic-applicant-v2'},
 ('heldout-07', 'what is your gpa'): {'category': 'drafted',
                                      'members': {'2.4 or below': 'unselected',
                                                  '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                  '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                  '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                  '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                  '3.6 or above (out of 4.0)': 'unselected',
                                                  '59% or below (canadian institutions)': 'unselected',
                                                  '60-69% (canadian institutions)': 'unselected',
                                                  '70-79% (canadian institutions)': 'unselected',
                                                  '80% or above (canadian institutions)': 'unselected'},
                                      'source': 'reviewed: required answer is not a verified applicant fact'},
 ('heldout-07', 'what is your graduation date?'): {'answer': 'Spring 2027',
                                                   'category': 'expected',
                                                   'members': {'earlier than fall 2026': 'unselected',
                                                               'fall 2026': 'unselected',
                                                               'later than summer 2027': 'unselected',
                                                               'spring 2027': 'selected'},
                                                   'source': 'reviewed from captured question/options and synthetic '
                                                             'profile'},
 ('heldout-08', 'are you currently enrolled in an accredited program pursuing one of the following degrees?'): {'answer': 'I '
                                                                                                                          'am '
                                                                                                                          'not '
                                                                                                                          'currently '
                                                                                                                          'enrolled '
                                                                                                                          'in '
                                                                                                                          'a '
                                                                                                                          "Master's "
                                                                                                                          'or '
                                                                                                                          'Doctoral '
                                                                                                                          'program',
                                                                                                                'category': 'expected',
                                                                                                                'members': {'doctoral degree (e.g., phd, edd, professional doctorate)': 'unselected',
                                                                                                                            "i am not currently enrolled in a master's or doctoral program": 'unselected',
                                                                                                                            "master's degree (e.g., ma, ms, mba)": 'unselected',
                                                                                                                            'other': 'unselected'},
                                                                                                                'source': 'education.degree'},
 ('heldout-08', 'are you hispanic/latino?'): {'answer': 'Decline To Self Identify',
                                              'category': 'expected',
                                              'members': {'decline to self identify': 'selected',
                                                          'no': 'unselected',
                                                          'yes': 'unselected'},
                                              'source': 'reviewed from captured question/options and synthetic '
                                                        'profile'},
 ('heldout-08', 'are you legally authorized to work in the country in which you are applying?'): {'answer': 'Yes',
                                                                                                  'category': 'expected',
                                                                                                  'members': {'no': 'unselected',
                                                                                                              'yes': 'selected'},
                                                                                                  'source': 'reviewed '
                                                                                                            'from '
                                                                                                            'captured '
                                                                                                            'question/options '
                                                                                                            'and '
                                                                                                            'synthetic '
                                                                                                            'profile'},
 ('heldout-08', 'bellevue, wa'): {'category': 'drafted',
                                  'members': {'bellevue, wa': 'unselected',
                                              'mountain view, ca': 'unselected',
                                              'san francisco, ca': 'unselected',
                                              'vancouver, canada': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'citizen or permanent resident of cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                        'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                    'none of the above': 'unselected',
                                                                                                    'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                    'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                        'source': 'reviewed: group '
                                                                                                  'requires an answer '
                                                                                                  'not settled by a '
                                                                                                  'verified fact'},
 ('heldout-08', 'country'): {'answer': 'United States +1',
                             'category': 'expected',
                             'members': {'afghanistan +93': 'unselected',
                                         'albania +355': 'unselected',
                                         'algeria +213': 'unselected',
                                         'american samoa +1': 'unselected',
                                         'andorra +376': 'unselected',
                                         'angola +244': 'unselected',
                                         'anguilla +1': 'unselected',
                                         'antigua & barbuda +1': 'unselected',
                                         'argentina +54': 'unselected',
                                         'armenia +374': 'unselected',
                                         'aruba +297': 'unselected',
                                         'ascension island +247': 'unselected',
                                         'australia +61': 'unselected',
                                         'austria +43': 'unselected',
                                         'azerbaijan +994': 'unselected',
                                         'bahamas +1': 'unselected',
                                         'bahrain +973': 'unselected',
                                         'bangladesh +880': 'unselected',
                                         'barbados +1': 'unselected',
                                         'belarus +375': 'unselected',
                                         'belgium +32': 'unselected',
                                         'belize +501': 'unselected',
                                         'benin +229': 'unselected',
                                         'bermuda +1': 'unselected',
                                         'bhutan +975': 'unselected',
                                         'bolivia +591': 'unselected',
                                         'bosnia & herzegovina +387': 'unselected',
                                         'botswana +267': 'unselected',
                                         'brazil +55': 'unselected',
                                         'british indian ocean territory +246': 'unselected',
                                         'british virgin islands +1': 'unselected',
                                         'brunei +673': 'unselected',
                                         'bulgaria +359': 'unselected',
                                         'burkina faso +226': 'unselected',
                                         'burundi +257': 'unselected',
                                         'cambodia +855': 'unselected',
                                         'cameroon +237': 'unselected',
                                         'canada +1': 'unselected',
                                         'cape verde +238': 'unselected',
                                         'caribbean netherlands +599': 'unselected',
                                         'cayman islands +1': 'unselected',
                                         'central african republic +236': 'unselected',
                                         'chad +235': 'unselected',
                                         'chile +56': 'unselected',
                                         'china +86': 'unselected',
                                         'christmas island +61': 'unselected',
                                         'cocos (keeling) islands +61': 'unselected',
                                         'colombia +57': 'unselected',
                                         'comoros +269': 'unselected',
                                         'congo - brazzaville +242': 'unselected',
                                         'congo - kinshasa +243': 'unselected',
                                         'cook islands +682': 'unselected',
                                         'costa rica +506': 'unselected',
                                         'croatia +385': 'unselected',
                                         'cuba +53': 'unselected',
                                         'curaçao +599': 'unselected',
                                         'cyprus +357': 'unselected',
                                         'czechia +420': 'unselected',
                                         'côte d’ivoire +225': 'unselected',
                                         'denmark +45': 'unselected',
                                         'djibouti +253': 'unselected',
                                         'dominica +1': 'unselected',
                                         'dominican republic +1': 'unselected',
                                         'ecuador +593': 'unselected',
                                         'egypt +20': 'unselected',
                                         'el salvador +503': 'unselected',
                                         'equatorial guinea +240': 'unselected',
                                         'eritrea +291': 'unselected',
                                         'estonia +372': 'unselected',
                                         'eswatini +268': 'unselected',
                                         'ethiopia +251': 'unselected',
                                         'falkland islands +500': 'unselected',
                                         'faroe islands +298': 'unselected',
                                         'fiji +679': 'unselected',
                                         'finland +358': 'unselected',
                                         'france +33': 'unselected',
                                         'french guiana +594': 'unselected',
                                         'french polynesia +689': 'unselected',
                                         'gabon +241': 'unselected',
                                         'gambia +220': 'unselected',
                                         'georgia +995': 'unselected',
                                         'germany +49': 'unselected',
                                         'ghana +233': 'unselected',
                                         'gibraltar +350': 'unselected',
                                         'greece +30': 'unselected',
                                         'greenland +299': 'unselected',
                                         'grenada +1': 'unselected',
                                         'guadeloupe +590': 'unselected',
                                         'guam +1': 'unselected',
                                         'guatemala +502': 'unselected',
                                         'guernsey +44': 'unselected',
                                         'guinea +224': 'unselected',
                                         'guinea-bissau +245': 'unselected',
                                         'guyana +592': 'unselected',
                                         'haiti +509': 'unselected',
                                         'honduras +504': 'unselected',
                                         'hong kong sar china +852': 'unselected',
                                         'hungary +36': 'unselected',
                                         'iceland +354': 'unselected',
                                         'india +91': 'unselected',
                                         'indonesia +62': 'unselected',
                                         'iran +98': 'unselected',
                                         'iraq +964': 'unselected',
                                         'ireland +353': 'unselected',
                                         'isle of man +44': 'unselected',
                                         'israel +972': 'unselected',
                                         'italy +39': 'unselected',
                                         'jamaica +1': 'unselected',
                                         'japan +81': 'unselected',
                                         'jersey +44': 'unselected',
                                         'jordan +962': 'unselected',
                                         'kazakhstan +7': 'unselected',
                                         'kenya +254': 'unselected',
                                         'kiribati +686': 'unselected',
                                         'kosovo +383': 'unselected',
                                         'kuwait +965': 'unselected',
                                         'kyrgyzstan +996': 'unselected',
                                         'laos +856': 'unselected',
                                         'latvia +371': 'unselected',
                                         'lebanon +961': 'unselected',
                                         'lesotho +266': 'unselected',
                                         'liberia +231': 'unselected',
                                         'libya +218': 'unselected',
                                         'liechtenstein +423': 'unselected',
                                         'lithuania +370': 'unselected',
                                         'luxembourg +352': 'unselected',
                                         'macao sar china +853': 'unselected',
                                         'madagascar +261': 'unselected',
                                         'malawi +265': 'unselected',
                                         'malaysia +60': 'unselected',
                                         'maldives +960': 'unselected',
                                         'mali +223': 'unselected',
                                         'malta +356': 'unselected',
                                         'marshall islands +692': 'unselected',
                                         'martinique +596': 'unselected',
                                         'mauritania +222': 'unselected',
                                         'mauritius +230': 'unselected',
                                         'mayotte +262': 'unselected',
                                         'mexico +52': 'unselected',
                                         'micronesia +691': 'unselected',
                                         'moldova +373': 'unselected',
                                         'monaco +377': 'unselected',
                                         'mongolia +976': 'unselected',
                                         'montenegro +382': 'unselected',
                                         'montserrat +1': 'unselected',
                                         'morocco +212': 'unselected',
                                         'mozambique +258': 'unselected',
                                         'myanmar (burma) +95': 'unselected',
                                         'namibia +264': 'unselected',
                                         'nauru +674': 'unselected',
                                         'nepal +977': 'unselected',
                                         'netherlands +31': 'unselected',
                                         'new caledonia +687': 'unselected',
                                         'new zealand +64': 'unselected',
                                         'nicaragua +505': 'unselected',
                                         'niger +227': 'unselected',
                                         'nigeria +234': 'unselected',
                                         'niue +683': 'unselected',
                                         'norfolk island +672': 'unselected',
                                         'north korea +850': 'unselected',
                                         'north macedonia +389': 'unselected',
                                         'northern mariana islands +1': 'unselected',
                                         'norway +47': 'unselected',
                                         'oman +968': 'unselected',
                                         'pakistan +92': 'unselected',
                                         'palau +680': 'unselected',
                                         'palestinian territories +970': 'unselected',
                                         'panama +507': 'unselected',
                                         'papua new guinea +675': 'unselected',
                                         'paraguay +595': 'unselected',
                                         'peru +51': 'unselected',
                                         'philippines +63': 'unselected',
                                         'poland +48': 'unselected',
                                         'portugal +351': 'unselected',
                                         'puerto rico +1': 'unselected',
                                         'qatar +974': 'unselected',
                                         'romania +40': 'unselected',
                                         'russia +7': 'unselected',
                                         'rwanda +250': 'unselected',
                                         'réunion +262': 'unselected',
                                         'samoa +685': 'unselected',
                                         'san marino +378': 'unselected',
                                         'saudi arabia +966': 'unselected',
                                         'senegal +221': 'unselected',
                                         'serbia +381': 'unselected',
                                         'seychelles +248': 'unselected',
                                         'sierra leone +232': 'unselected',
                                         'singapore +65': 'unselected',
                                         'sint maarten +1': 'unselected',
                                         'slovakia +421': 'unselected',
                                         'slovenia +386': 'unselected',
                                         'solomon islands +677': 'unselected',
                                         'somalia +252': 'unselected',
                                         'south africa +27': 'unselected',
                                         'south korea +82': 'unselected',
                                         'south sudan +211': 'unselected',
                                         'spain +34': 'unselected',
                                         'sri lanka +94': 'unselected',
                                         'st. barthélemy +590': 'unselected',
                                         'st. helena +290': 'unselected',
                                         'st. kitts & nevis +1': 'unselected',
                                         'st. lucia +1': 'unselected',
                                         'st. martin +590': 'unselected',
                                         'st. pierre & miquelon +508': 'unselected',
                                         'st. vincent & grenadines +1': 'unselected',
                                         'sudan +249': 'unselected',
                                         'suriname +597': 'unselected',
                                         'svalbard & jan mayen +47': 'unselected',
                                         'sweden +46': 'unselected',
                                         'switzerland +41': 'unselected',
                                         'syria +963': 'unselected',
                                         'são tomé & príncipe +239': 'unselected',
                                         'taiwan +886': 'unselected',
                                         'tajikistan +992': 'unselected',
                                         'tanzania +255': 'unselected',
                                         'thailand +66': 'unselected',
                                         'timor-leste +670': 'unselected',
                                         'togo +228': 'unselected',
                                         'tokelau +690': 'unselected',
                                         'tonga +676': 'unselected',
                                         'trinidad & tobago +1': 'unselected',
                                         'tunisia +216': 'unselected',
                                         'turkey +90': 'unselected',
                                         'turkmenistan +993': 'unselected',
                                         'turks & caicos islands +1': 'unselected',
                                         'tuvalu +688': 'unselected',
                                         'u.s. virgin islands +1': 'unselected',
                                         'uganda +256': 'unselected',
                                         'ukraine +380': 'unselected',
                                         'united arab emirates +971': 'unselected',
                                         'united kingdom +44': 'unselected',
                                         'united states +1': 'selected',
                                         'uruguay +598': 'unselected',
                                         'uzbekistan +998': 'unselected',
                                         'vanuatu +678': 'unselected',
                                         'vatican city +39': 'unselected',
                                         'venezuela +58': 'unselected',
                                         'vietnam +84': 'unselected',
                                         'wallis & futuna +681': 'unselected',
                                         'western sahara +212': 'unselected',
                                         'yemen +967': 'unselected',
                                         'zambia +260': 'unselected',
                                         'zimbabwe +263': 'unselected',
                                         'åland islands +358': 'unselected'},
                             'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-08', 'degree'): {'answer': 'Bachelor of Science', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-08', 'do you currently or have you previously worked for databricks in the past?'): {'answer': 'No',
                                                                                                'category': 'expected',
                                                                                                'members': {'no': 'selected',
                                                                                                            'yes - i currently work at databricks': 'unselected',
                                                                                                            'yes - previous contractor': 'unselected',
                                                                                                            'yes - previous full-time employee': 'unselected',
                                                                                                            'yes - previous intern': 'unselected'},
                                                                                                'source': 'reviewed '
                                                                                                          'from '
                                                                                                          'captured '
                                                                                                          'question/options '
                                                                                                          'and '
                                                                                                          'synthetic '
                                                                                                          'profile'},
 ('heldout-08', 'do you now or will you in the future need sponsorship for employment visa status in the country in which you are applying?'): {'answer': 'No',
                                                                                                                                                'category': 'expected',
                                                                                                                                                'members': {'no': 'selected',
                                                                                                                                                            'yes': 'unselected'},
                                                                                                                                                'source': 'reviewed '
                                                                                                                                                          'from '
                                                                                                                                                          'captured '
                                                                                                                                                          'question/options '
                                                                                                                                                          'and '
                                                                                                                                                          'synthetic '
                                                                                                                                                          'profile'},
 ('heldout-08', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'end date month'): {'answer': 'May',
                                    'category': 'expected',
                                    'members': {'april': 'unselected',
                                                'august': 'unselected',
                                                'december': 'unselected',
                                                'february': 'unselected',
                                                'january': 'unselected',
                                                'july': 'unselected',
                                                'june': 'unselected',
                                                'march': 'unselected',
                                                'may': 'unselected',
                                                'november': 'unselected',
                                                'october': 'unselected',
                                                'september': 'unselected'},
                                    'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'end date year'): {'answer': '2027',
                                   'category': 'expected',
                                   'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'gender'): {'answer': 'Decline To Self Identify',
                            'category': 'expected',
                            'members': {'decline to self identify': 'selected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-08', 'how did you hear about this job?'): {'answer': 'LinkedIn',
                                                      'category': 'expected',
                                                      'source': 'screening.referral_source'},
 ('heldout-08', 'individual granted asylum in the u.s.'): {'category': 'drafted',
                                                           'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                       'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                       'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                       'individual granted refugee status in the u.s.': 'unselected',
                                                                       'none of these apply to me': 'unselected',
                                                                       'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                       'u.s. citizen': 'unselected',
                                                                       'u.s. non-citizen national': 'unselected',
                                                                       'u.s. permanent resident (green card holder)': 'unselected'},
                                                           'source': 'reviewed: group requires an answer not settled '
                                                                     'by a verified fact'},
 ('heldout-08', 'individual granted citizenship in a country other than cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                                              'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                                          'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                          'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                          'individual granted refugee status in the u.s.': 'unselected',
                                                                                                                          'none of these apply to me': 'unselected',
                                                                                                                          'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                                          'u.s. citizen': 'unselected',
                                                                                                                          'u.s. non-citizen national': 'unselected',
                                                                                                                          'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                              'source': 'reviewed: '
                                                                                                                        'group '
                                                                                                                        'requires '
                                                                                                                        'an '
                                                                                                                        'answer '
                                                                                                                        'not '
                                                                                                                        'settled '
                                                                                                                        'by '
                                                                                                                        'a '
                                                                                                                        'verified '
                                                                                                                        'fact'},
 ('heldout-08', 'individual granted permanent residency in a country other than cuba, iran, north korea, or syria'): {'category': 'drafted',
                                                                                                                      'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                                                  'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                  'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                  'individual granted refugee status in the u.s.': 'unselected',
                                                                                                                                  'none of these apply to me': 'unselected',
                                                                                                                                  'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                                                  'u.s. citizen': 'unselected',
                                                                                                                                  'u.s. non-citizen national': 'unselected',
                                                                                                                                  'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                                      'source': 'reviewed: '
                                                                                                                                'group '
                                                                                                                                'requires '
                                                                                                                                'an '
                                                                                                                                'answer '
                                                                                                                                'not '
                                                                                                                                'settled '
                                                                                                                                'by '
                                                                                                                                'a '
                                                                                                                                'verified '
                                                                                                                                'fact'},
 ('heldout-08', 'individual granted refugee status in the u.s.'): {'category': 'drafted',
                                                                   'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                               'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                               'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                               'individual granted refugee status in the u.s.': 'unselected',
                                                                               'none of these apply to me': 'unselected',
                                                                               'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                               'u.s. citizen': 'unselected',
                                                                               'u.s. non-citizen national': 'unselected',
                                                                               'u.s. permanent resident (green card holder)': 'unselected'},
                                                                   'source': 'reviewed: group requires an answer not '
                                                                             'settled by a verified fact'},
 ('heldout-08', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'location (city)'): {'answer': 'San Francisco, California',
                                     'category': 'expected',
                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'mountain view, ca'): {'category': 'drafted',
                                       'members': {'bellevue, wa': 'unselected',
                                                   'mountain view, ca': 'unselected',
                                                   'san francisco, ca': 'unselected',
                                                   'vancouver, canada': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'none of the above'): {'category': 'drafted',
                                       'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                   'none of the above': 'unselected',
                                                   'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                   'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'none of these apply to me'): {'category': 'drafted',
                                               'members': {'individual granted asylum in the u.s.': 'unselected',
                                                           'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted refugee status in the u.s.': 'unselected',
                                                           'none of these apply to me': 'unselected',
                                                           'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                           'u.s. citizen': 'unselected',
                                                           'u.s. non-citizen national': 'unselected',
                                                           'u.s. permanent resident (green card holder)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-08', 'not applicable (i.e., i selected “none of the above” for the prior question)'): {'category': 'drafted',
                                                                                                  'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                                                              'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                              'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                                                              'individual granted refugee status in the u.s.': 'unselected',
                                                                                                              'none of these apply to me': 'unselected',
                                                                                                              'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                                                              'u.s. citizen': 'unselected',
                                                                                                              'u.s. non-citizen national': 'unselected',
                                                                                                              'u.s. permanent resident (green card holder)': 'unselected'},
                                                                                                  'source': 'reviewed: '
                                                                                                            'group '
                                                                                                            'requires '
                                                                                                            'an answer '
                                                                                                            'not '
                                                                                                            'settled '
                                                                                                            'by a '
                                                                                                            'verified '
                                                                                                            'fact'},
 ('heldout-08', 'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine'): {'category': 'drafted',
                                                                                                                                                          'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                                                                      'none of the above': 'unselected',
                                                                                                                                                                      'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                                                                      'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                    'group '
                                                                                                                                                                    'requires '
                                                                                                                                                                    'an '
                                                                                                                                                                    'answer '
                                                                                                                                                                    'not '
                                                                                                                                                                    'settled '
                                                                                                                                                                    'by '
                                                                                                                                                                    'a '
                                                                                                                                                                    'verified '
                                                                                                                                                                    'fact'},
 ('heldout-08', 'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role'): {'category': 'drafted',
                                                                                                                  'members': {'citizen or permanent resident of cuba, iran, north korea, or syria': 'unselected',
                                                                                                                              'none of the above': 'unselected',
                                                                                                                              'ordinarily a resident of cuba, iran, north korea, syria or the crimea, donetsk, luhansk, zaporizhzhia, or kherson regions of ukraine': 'unselected',
                                                                                                                              'ordinarily a resident of russia or belarus and not willing to relocate for a databricks role': 'unselected'},
                                                                                                                  'source': 'reviewed: '
                                                                                                                            'group '
                                                                                                                            'requires '
                                                                                                                            'an '
                                                                                                                            'answer '
                                                                                                                            'not '
                                                                                                                            'settled '
                                                                                                                            'by '
                                                                                                                            'a '
                                                                                                                            'verified '
                                                                                                                            'fact'},
 ('heldout-08', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'please provide a recent transcript of your graduate studies'): {'category': 'drafted',
                                                                                 'source': 'reviewed: required answer '
                                                                                           'is not a verified '
                                                                                           'applicant fact or unique '
                                                                                           'standing essay'},
 ('heldout-08', 'please provide a recent transcript of your phd studies (if applicable)'): {'blank': True,
                                                                                            'category': 'expected',
                                                                                            'source': 'reviewed: '
                                                                                                      'optional field '
                                                                                                      'remains empty'},
 ('heldout-08', 'please provide a transcript of your undergraduate studies'): {'category': 'drafted',
                                                                               'source': 'reviewed: required answer is '
                                                                                         'not a verified applicant '
                                                                                         'fact or unique standing '
                                                                                         'essay'},
 ('heldout-08', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-08', 'san francisco, ca'): {'category': 'drafted',
                                       'members': {'bellevue, wa': 'unselected',
                                                   'mountain view, ca': 'unselected',
                                                   'san francisco, ca': 'unselected',
                                                   'vancouver, canada': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'u.s. citizen'): {'category': 'drafted',
                                  'members': {'individual granted asylum in the u.s.': 'unselected',
                                              'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                              'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                              'individual granted refugee status in the u.s.': 'unselected',
                                              'none of these apply to me': 'unselected',
                                              'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                              'u.s. citizen': 'unselected',
                                              'u.s. non-citizen national': 'unselected',
                                              'u.s. permanent resident (green card holder)': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'u.s. non-citizen national'): {'category': 'drafted',
                                               'members': {'individual granted asylum in the u.s.': 'unselected',
                                                           'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                           'individual granted refugee status in the u.s.': 'unselected',
                                                           'none of these apply to me': 'unselected',
                                                           'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                           'u.s. citizen': 'unselected',
                                                           'u.s. non-citizen national': 'unselected',
                                                           'u.s. permanent resident (green card holder)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-08', 'u.s. permanent resident (green card holder)'): {'category': 'drafted',
                                                                 'members': {'individual granted asylum in the u.s.': 'unselected',
                                                                             'individual granted citizenship in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                             'individual granted permanent residency in a country other than cuba, iran, north korea, or syria': 'unselected',
                                                                             'individual granted refugee status in the u.s.': 'unselected',
                                                                             'none of these apply to me': 'unselected',
                                                                             'not applicable (i.e., i selected “none of the above” for the prior question)': 'unselected',
                                                                             'u.s. citizen': 'unselected',
                                                                             'u.s. non-citizen national': 'unselected',
                                                                             'u.s. permanent resident (green card holder)': 'unselected'},
                                                                 'source': 'reviewed: group requires an answer not '
                                                                           'settled by a verified fact'},
 ('heldout-08', 'vancouver, canada'): {'category': 'drafted',
                                       'members': {'bellevue, wa': 'unselected',
                                                   'mountain view, ca': 'unselected',
                                                   'san francisco, ca': 'unselected',
                                                   'vancouver, canada': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-08', 'veteran status'): {'answer': "I don't wish to answer",
                                    'category': 'expected',
                                    'members': {'i am not a protected veteran': 'unselected',
                                                "i don't wish to answer": 'selected',
                                                'i identify as one or more of the classifications of a protected veteran': 'unselected'},
                                    'source': 'reviewed from captured question/options and synthetic profile'},
 ('heldout-08', 'website'): {'answer': 'https://example.test/',
                             'category': 'expected',
                             'source': 'profile:synthetic-applicant-v2'},
 ('heldout-08', 'what is your gpa'): {'category': 'drafted',
                                      'members': {'2.4 or below': 'unselected',
                                                  '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                  '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                  '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                  '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                  '3.6 or above (out of 4.0)': 'unselected',
                                                  '59% or below (canadian institutions)': 'unselected',
                                                  '60-69% (canadian institutions)': 'unselected',
                                                  '70-79% (canadian institutions)': 'unselected',
                                                  '80% or above (canadian institutions)': 'unselected'},
                                      'source': 'reviewed: required answer is not a verified applicant fact'},
 ('heldout-08', 'what is your graduation date?'): {'category': 'drafted',
                                                   'members': {'earlier than fall 2027': 'unselected',
                                                               'fall 2027': 'unselected',
                                                               'later than summer 2028': 'unselected',
                                                               'spring 2028': 'unselected'},
                                                   'source': 'reviewed: required answer is not a verified applicant '
                                                             'fact'},
 ('heldout-09', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-09', 'degree'): {'answer_prefix': 'Bachelor', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-09', 'discipline'): {'answer': 'Computer Science',
                                'category': 'expected',
                                'source': 'education.field_of_study'},
 ('heldout-09', 'do you require immigration sponsorship to work for affirm in the united states?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'sponsorship '
                                                                                                               '+ '
                                                                                                               'posting.location'},
 ('heldout-09', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-09', 'end date month'): {'answer_prefix': 'May', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-09', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-09', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-09', 'github'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('heldout-09', 'have you previously been employed at affirm for any length of time?'): {'answer': 'No',
                                                                                         'category': 'expected',
                                                                                         'source': 'screening.previous_employers'},
 ('heldout-09', 'how did you first learn about affirm as an employer?'): {'answer_prefix': 'LinkedIn',
                                                                          'category': 'expected',
                                                                          'source': 'screening.referral_source'},
 ('heldout-09', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'decline': True,
                                                            'source': 'eeo.preference.decline_to_answer'},
 ('heldout-09', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'decline': True,
                                                           'source': 'eeo.preference.decline_to_answer'},
 ('heldout-09', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-09', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-09', 'location (city)'): {'answer_prefix': 'San Francisco',
                                     'category': 'expected',
                                     'source': 'contact.location'},
 ('heldout-09', 'name pronunciation'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-09', 'other links'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-09', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-09', 'preferred first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-09', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('heldout-09', 'pronouns'): {'category': 'drafted', 'source': 'reviewed: required profile fact absent'},
 ('heldout-09', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-09', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'education.institution'},
 ('heldout-09', 'start date month'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-09', 'start date year'): {'category': 'drafted',
                                     'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                               'standing essay'},
 ('heldout-09', 'which u.s. state or canadian province do you reside in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('heldout-09', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'answer': 'No',
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'sponsorship '
                                                                                                                                                           '+ '
                                                                                                                                                           'posting.location'},
 ('heldout-10', 'are you hispanic/latino?'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-10', 'degree'): {'answer_prefix': 'Bachelor', 'category': 'expected', 'source': 'education.degree'},
 ('heldout-10', 'discipline'): {'answer': 'Computer Science',
                                'category': 'expected',
                                'source': 'education.field_of_study'},
 ('heldout-10', 'do you require immigration sponsorship to work for affirm in the united states?'): {'answer': 'No',
                                                                                                     'category': 'expected',
                                                                                                     'source': 'sponsorship '
                                                                                                               '+ '
                                                                                                               'posting.location'},
 ('heldout-10', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-10', 'end date month'): {'answer_prefix': 'May', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-10', 'end date year'): {'answer': '2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-10', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-10', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'github'): {'answer': 'https://github.com/example-candidate',
                            'category': 'expected',
                            'source': 'links.github'},
 ('heldout-10', 'have you previously been employed at affirm for any length of time?'): {'answer': 'No',
                                                                                         'category': 'expected',
                                                                                         'source': 'screening.previous_employers'},
 ('heldout-10', 'how did you first learn about affirm as an employer?'): {'answer_prefix': 'LinkedIn',
                                                                          'category': 'expected',
                                                                          'source': 'screening.referral_source'},
 ('heldout-10', 'how do you identify? (gender identity)'): {'category': 'expected',
                                                            'decline': True,
                                                            'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'how do you identify? (race/ethnicity)'): {'category': 'expected',
                                                           'decline': True,
                                                           'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-10', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-10', 'location (city)'): {'answer_prefix': 'San Francisco',
                                     'category': 'expected',
                                     'source': 'contact.location'},
 ('heldout-10', 'name pronunciation'): {'blank': True,
                                        'category': 'expected',
                                        'source': 'reviewed: optional field remains empty'},
 ('heldout-10', 'other links'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-10', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-10', 'preferred name'): {'answer': 'Mo', 'category': 'expected', 'source': 'contact.preferred_name'},
 ('heldout-10', 'pronouns'): {'category': 'drafted', 'source': 'reviewed: required profile fact absent'},
 ('heldout-10', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-10', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'education.institution'},
 ('heldout-10', 'start date month'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-10', 'start date year'): {'category': 'drafted',
                                     'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                               'standing essay'},
 ('heldout-10', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-10', 'which u.s. state or canadian province do you reside in?'): {'answer': 'California',
                                                                             'category': 'expected',
                                                                             'source': 'contact.region'},
 ('heldout-10', 'will you require immigration sponsorship at any point in the future to maintain authorization to work in the united states?'): {'answer': 'No',
                                                                                                                                                 'category': 'expected',
                                                                                                                                                 'source': 'sponsorship '
                                                                                                                                                           '+ '
                                                                                                                                                           'posting.location'},
 ('heldout-11', 'are you currently located in the united states or canada?'): {'answer': 'Yes',
                                                                               'category': 'expected',
                                                                               'source': 'contact.country'},
 ('heldout-11', 'are you hispanic/latino?'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'are you subject to any employment agreements and/or post-employment restrictions with your current employer or a past employer?'): {'answer': 'No',
                                                                                                                                                     'category': 'expected',
                                                                                                                                                     'source': 'screening.bound_by_restrictive_agreement'},
 ('heldout-11', 'cover letter'): {'answer': 'morgan-example-cover-letter.pdf',
                                  'category': 'expected',
                                  'source': 'profile:synthetic cover letter'},
 ('heldout-11', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-11', 'first name'): {'answer': 'Morgan', 'category': 'expected', 'source': 'contact.first_name'},
 ('heldout-11', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'have you managed renewals, accounts, or customer contracts for a software, saas, or subscription-based product?'): {'category': 'drafted',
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
 ('heldout-11', 'have you previously worked at or consulted for gitlab?'): {'answer': 'No',
                                                                            'category': 'expected',
                                                                            'source': 'screening.previous_employers'},
 ('heldout-11', 'it is important to us to create an accessible and inclusive interview experience. please let us know if there are any adjustments we can make to assist you during the hiring and interview process.'): {'blank': True,
                                                                                                                                                                                                                          'category': 'expected',
                                                                                                                                                                                                                          'source': 'reviewed: '
                                                                                                                                                                                                                                    'optional '
                                                                                                                                                                                                                                    'field '
                                                                                                                                                                                                                                    'remains '
                                                                                                                                                                                                                                    'empty'},
 ('heldout-11', 'last name'): {'answer': 'Example', 'category': 'expected', 'source': 'contact.last_name'},
 ('heldout-11', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'links.linkedin'},
 ('heldout-11', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-11', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-11', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-11', 'what is your current country of residence?'): {'answer': 'United States',
                                                                'category': 'expected',
                                                                'source': 'contact.country'},
 ('heldout-11', "what's the name you'd prefer us to use throughout the interview process?"): {'blank': True,
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'optional '
                                                                                                        'field remains '
                                                                                                        'empty'},
 ('heldout-11', 'what’s the largest number of customer accounts you’ve managed at one time?'): {'category': 'drafted',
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
 ('heldout-11', 'will you now or in the future require sponsorship for a visa to remain in your current location?'): {'answer': 'No',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'sponsorship '
                                                                                                                                '+ '
                                                                                                                                'posting.location'},
 ('heldout-12', 'american indian or alaska native'): {'blank': True,
                                                      'category': 'expected',
                                                      'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'are you legally authorized to work in the country where this job is located? (required) 8e5fc975'): {'answer': 'Yes',
                                                                                                                      'category': 'expected',
                                                                                                                      'source': 'work_authorization.countries '
                                                                                                                                '+ '
                                                                                                                                'posting.location'},
 ('heldout-12', 'asian'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'black or african american'): {'blank': True,
                                               'category': 'expected',
                                               'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'by selecting "i agree", i understand that the information i have provided as part of this job application will be processed in accordance with toast\'s applicant privacy statement. (required) cff70d31'): {'affirm': True,
                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                              'source': 'standing.consents.privacy_acknowledgement'},
 ('heldout-12', 'cover letter 2e962bcc'): {'answer': 'morgan-example-cover-letter.pdf',
                                           'category': 'expected',
                                           'source': 'profile:synthetic cover letter'},
 ('heldout-12', 'do you now, or will you ever, require employment sponsorship to work in the country where this job is located? (required) 80ba754b'): {'answer': 'No',
                                                                                                                                                        'category': 'expected',
                                                                                                                                                        'source': 'sponsorship '
                                                                                                                                                                  '+ '
                                                                                                                                                                  'posting.location'},
 ('heldout-12', 'email (required) a9986840'): {'answer': 'morgan@example.test',
                                               'category': 'expected',
                                               'source': 'contact.email'},
 ('heldout-12', 'gender identity 4c9b2af8'): {'category': 'expected',
                                              'decline': True,
                                              'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', 'hispanic, latinx, or spanish origin'): {'category': 'expected',
                                                         'decline': True,
                                                         'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', "i don't wish to answer"): {'blank': True,
                                            'category': 'expected',
                                            'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'legal first name (required) 3c14a23d'): {'answer': 'Morgan',
                                                          'category': 'expected',
                                                          'source': 'contact.first_name'},
 ('heldout-12', 'legal last name (required) ba0c103f'): {'answer': 'Example',
                                                         'category': 'expected',
                                                         'source': 'contact.last_name'},
 ('heldout-12', 'linkedin profile 661620c8'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                               'category': 'expected',
                                               'source': 'links.linkedin'},
 ('heldout-12', 'location (required) 23a0696f'): {'category': 'drafted',
                                                  'source': 'reviewed: required answer is not a verified applicant '
                                                            'fact or unique standing essay'},
 ('heldout-12', 'middle eastern or north african'): {'blank': True,
                                                     'category': 'expected',
                                                     'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'native hawaiian or other pacific islander'): {'blank': True,
                                                               'category': 'expected',
                                                               'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'phone (required) e57e0ed6'): {'answer': '+14155550139',
                                               'category': 'expected',
                                               'source': 'contact.phone'},
 ('heldout-12', 'resume (required) cca667d8'): {'answer': 'morgan-example-resume.pdf',
                                                'category': 'expected',
                                                'source': 'profile:synthetic resume'},
 ('heldout-12', 'search by job title, location, department, category, etc.'): {'blank': True,
                                                                               'category': 'expected',
                                                                               'source': 'reviewed: optional field '
                                                                                         'remains empty'},
 ('heldout-12', 'something not listed above'): {'blank': True,
                                                'category': 'expected',
                                                'source': 'reviewed: optional field remains empty'},
 ('heldout-12', 'veteran status 43dbaba0'): {'category': 'expected',
                                             'decline': True,
                                             'source': 'eeo.preference.decline_to_answer'},
 ('heldout-12', 'website 0991b884'): {'answer': 'https://example.test/',
                                      'category': 'expected',
                                      'source': 'links.website'},
 ('heldout-12', "what's your postal code? (required) 572956ee"): {'answer': '94107',
                                                                  'category': 'expected',
                                                                  'source': 'contact.postal_code'},
 ('heldout-12', 'white'): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', '(optional) if you selected other or would like to expand on the above, feel free to do so below'): {'blank': True,
                                                                                                                     'category': 'expected',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'optional '
                                                                                                                               'field '
                                                                                                                               'remains '
                                                                                                                               'empty'},
 ('heldout-13', 'are you a member of any of the following student groups?'): {'blank': True,
                                                                              'category': 'expected',
                                                                              'source': 'reviewed: optional field '
                                                                                        'remains empty'},
 ('heldout-13', 'are you authorized to work in the united states?'): {'answer': ['Yes'],
                                                                      'category': 'expected',
                                                                      'members': {'no': 'unselected',
                                                                                  'yes': 'selected'},
                                                                      'source': 'work_authorization.countries + '
                                                                                'posting.location'},
 ('heldout-13', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-13', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-13', 'current school or university'): {'blank': True,
                                                  'category': 'expected',
                                                  'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'disability status'): {'category': 'expected',
                                       'decline': True,
                                       'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-13', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-13', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-13', 'how did you hear about us?'): {'category': 'drafted',
                                                'source': 'reviewed: LinkedIn matches two options'},
 ('heldout-13', 'if "industry conference" or "other," please provide more details'): {'blank': True,
                                                                                      'category': 'expected',
                                                                                      'source': 'reviewed: optional '
                                                                                                'field remains empty'},
 ('heldout-13', 'if yes, what type of sponsorship?'): {'blank': True,
                                                       'category': 'expected',
                                                       'source': 'reviewed: conditional follow-up; sponsorship is No'},
 ('heldout-13', 'if you are currently enrolled in or have graduated from a university within the past 24 months, what is your current or final gpa?'): {'category': 'drafted',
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
 ('heldout-13', 'if you selected "a protected individual" or "other" to the above question, please explain further.'): {'blank': True,
                                                                                                                        'category': 'expected',
                                                                                                                        'source': 'reviewed: '
                                                                                                                                  'optional '
                                                                                                                                  'field '
                                                                                                                                  'remains '
                                                                                                                                  'empty'},
 ('heldout-13', 'if you selected other above, please specify below'): {'blank': True,
                                                                       'category': 'expected',
                                                                       'source': 'reviewed: optional field remains '
                                                                                 'empty'},
 ('heldout-13', 'if you selected other, please specify below'): {'blank': True,
                                                                 'category': 'expected',
                                                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', "if you're interested in software development roles, please breifly describe your c++ experience"): {'blank': True,
                                                                                                                     'category': 'expected',
                                                                                                                     'source': 'reviewed: '
                                                                                                                               'optional '
                                                                                                                               'field '
                                                                                                                               'remains '
                                                                                                                               'empty'},
 ('heldout-13', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-13', 'optional comments on gpa'): {'blank': True,
                                              'category': 'expected',
                                              'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-13', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-13', 'please state your full legal name'): {'answer': 'Morgan Example',
                                                       'category': 'expected',
                                                       'source': 'contact.full_name'},
 ('heldout-13', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-13', 'shield ai provides technology, services, and support to the united states military and allied forces with their various missions. if selected for employment with shield ai, your contributions will directly relate to and/or support these missions. are there any reasons why you would not be able to fully contribute in support of the u.s. military and allied forces?'): {'category': 'drafted',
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
 ('heldout-13', "shield ai's mission is to protect service members and civilians with intelligent systems, and our values center on doing what honor dictates, leading as a servant, and pursuing excellence. which of these resonates most with you, and how has it shown up in your own work, studies, or life experiences?"): {'blank': True,
                                                                                                                                                                                                                                                                                                                                  'category': 'expected',
                                                                                                                                                                                                                                                                                                                                  'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                            'optional '
                                                                                                                                                                                                                                                                                                                                            'field '
                                                                                                                                                                                                                                                                                                                                            'remains '
                                                                                                                                                                                                                                                                                                                                            'empty'},
 ('heldout-13', "tell us about your two strongest technical accomplishments from school or past internships. choose examples that best showcase your technical depth and make the case for why you'd be a great fit at shield ai."): {'blank': True,
                                                                                                                                                                                                                                      'category': 'expected',
                                                                                                                                                                                                                                      'source': 'reviewed: '
                                                                                                                                                                                                                                                'optional '
                                                                                                                                                                                                                                                'field '
                                                                                                                                                                                                                                                'remains '
                                                                                                                                                                                                                                                'empty'},
 ('heldout-13', 'this position may require access to information and technology that is subject to export controls, such as ear. are you any of the following?'): {'category': 'drafted',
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
 ('heldout-13', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-13', 'what degree are you currently pursuing?'): {'answer': ['Bachelor’s degree'],
                                                             'category': 'expected',
                                                             'members': {'associate degree': 'unselected',
                                                                         'bachelor’s degree': 'selected',
                                                                         'master’s degree': 'unselected',
                                                                         'other': 'unselected',
                                                                         'phd or other doctoral degree': 'unselected'},
                                                             'source': 'education[0].degree (Bachelor of Science, ends '
                                                                       '2027)'},
 ('heldout-13', 'when did you begin your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'category': 'drafted',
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
 ('heldout-13', 'when do you expect to complete your current degree program? please answer in mm/yyyy format (e.g. 08/2022)'): {'answer': '05/2027',
                                                                                                                                'category': 'expected',
                                                                                                                                'source': 'education.end_date'},
 ('heldout-13', 'which degrees have you already completed, if any? select all that apply.'): {'blank': True,
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'optional '
                                                                                                        'field remains '
                                                                                                        'empty'},
 ('heldout-13', 'which location are you applying for?'): {'blank': True,
                                                          'category': 'expected',
                                                          'source': 'reviewed: optional field remains empty'},
 ('heldout-13', 'which of our office(s) would you be willing to work from/relocate to? select all that apply'): {'category': 'drafted',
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
 ('heldout-13', 'will you require sponsorship for employment now or in the future?'): {'answer': ['No'],
                                                                                       'category': 'expected',
                                                                                       'members': {'no': 'selected',
                                                                                                   'yes': 'unselected'},
                                                                                       'source': 'sponsorship + '
                                                                                                 'posting.location'},
 ('heldout-14', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-14', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-14', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-14', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-14', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-14', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-14', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-14', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-14', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-14', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-14', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-15', 'are you able to commit to working a standard 40-hour, monday-friday work week during the program?'): {'category': 'drafted',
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
 ('heldout-15', 'are you able to participate in all 10 weeks of the program (june 7 - aug 13)?'): {'category': 'drafted',
                                                                                                   'source': 'reviewed: '
                                                                                                             'required '
                                                                                                             'answer '
                                                                                                             'is not a '
                                                                                                             'verified '
                                                                                                             'applicant '
                                                                                                             'fact or '
                                                                                                             'unique '
                                                                                                             'standing '
                                                                                                             'essay'},
 ('heldout-15', 'are you able to work from our boulder, co, office location? if not, unfortunately you are ineligible for our program.'): {'category': 'drafted',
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
 ('heldout-15', 'at viget, application developers build the back-end logic and data behind web applications using frameworks like ruby on rails; javascript developers build interactive applications using react; and ui developers craft accessible, responsive interfaces with html and css. which of these tracks interests you most? please share a recent experience related to your chosen track and your role in it, such as a class project or personal exploration.'): {'category': 'drafted',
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
 ('heldout-15', 'briefly describe a recent web application you worked on. share specifics about the languages and frameworks used, the team you worked with, and any challenges you encountered.'): {'category': 'drafted',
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
 ('heldout-15', 'choose one prompt and then complete this sentence: “one example of how i’ve [prompt] recently is…” prompt options: taken initiative; been resilient; sought feedback; created community; took a chance; learned from failure.'): {'category': 'drafted',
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
 ('heldout-15', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-15', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-15', 'do you have the permanent, legal right to work in the u.s.? (we are only able to evaluate us citizens and green card holders/permanent residents. we do not offer visa sponsorship, cpt, or opt.) if you do not meet this requirement, unfortunately you are ineligible for our program.'): {'answer': ['Yes'],
                                                                                                                                                                                                                                                                                                              'category': 'expected',
                                                                                                                                                                                                                                                                                                              'members': {'no': 'unselected',
                                                                                                                                                                                                                                                                                                                          'yes': 'selected'},
                                                                                                                                                                                                                                                                                                              'source': 'screening.citizenships '
                                                                                                                                                                                                                                                                                                                        '(United '
                                                                                                                                                                                                                                                                                                                        'States)'},
 ('heldout-15', 'during the internship evaluation process we expect you may use ai tools for research, preparation, and basic proofreading of your writing. however, you may not submit any assignments (writing, coding, designing) produced by an ai tool, nor may you use ai tools to provide real-time guidance to our questions during a live interview. for more information about why, please refer to our faq doc linked in the job description.'): {'category': 'drafted',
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
 ('heldout-15', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-15', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-15', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'if you do not live near boulder, co, what is your plan for relocation during the internship? note: we do not provide housing or cover relocation costs.'): {'category': 'drafted',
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
 ('heldout-15', "if you're comfortable sharing, let us know what pronouns you use so that we can address you correctly."): {'blank': True,
                                                                                                                            'category': 'expected',
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'optional '
                                                                                                                                      'profile '
                                                                                                                                      'fact '
                                                                                                                                      'absent'},
 ('heldout-15', 'if you’d like to elaborate on your eligibility - related to visa status, location, dates, or hours - please do so here.'): {'blank': True,
                                                                                                                                             'category': 'expected',
                                                                                                                                             'source': 'reviewed: '
                                                                                                                                                       'optional '
                                                                                                                                                       'field '
                                                                                                                                                       'remains '
                                                                                                                                                       'empty'},
 ('heldout-15', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-15', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-15', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-15', "please record a ~2 minute video of yourself. introduce yourself and tell us why you want to spend the summer as a viget intern. share things like what you hope to learn and why you're a good fit. be specific! share a link to your video here."): {'category': 'drafted',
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
 ('heldout-15', 'portfolio / personal site url'): {'answer': 'https://example.test/',
                                                   'category': 'expected',
                                                   'source': 'links.website'},
 ('heldout-15', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-15', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-15', 'what have you done so far to prepare for a career in your chosen discipline (product design, development, etc.)? give 1-5 specific examples in a list format. we’ll ask you about these examples in subsequent interviews.'): {'category': 'drafted',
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
 ('heldout-15', "what is one trend or advancement in web development that you're excited about? why? what have you done to learn about it? please be specific."): {'answer_prefix': 'LinkedIn',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'screening.referral_source'},
 ('heldout-16', 'are you authorized to work in the us?'): {'answer': 'Yes',
                                                           'category': 'expected',
                                                           'source': 'work_authorization.countries + posting.location'},
 ('heldout-16', "are you currently pursuing a bachelor's degree? and will you be continuing to pursue that degree following summer 2027?"): {'category': 'drafted',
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
 ('heldout-16', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-16', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-16', 'disability status'): {'category': 'expected',
                                       'decline': True,
                                       'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'do you now or will you ever require sponsorship for a work visa?'): {'answer': 'No',
                                                                                      'category': 'expected',
                                                                                      'source': 'sponsorship + '
                                                                                                'posting.location'},
 ('heldout-16', 'does your work authorization now, or will it in the future, involve cpt (curricular practical training) or opt (optional practical training)?'): {'answer': 'No',
                                                                                                                                                                   'category': 'expected',
                                                                                                                                                                   'source': 'screening.citizenships '
                                                                                                                                                                             '(United '
                                                                                                                                                                             'States): '
                                                                                                                                                                             'no '
                                                                                                                                                                             'CPT/OPT'},
 ('heldout-16', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-16', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-16', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'how did you hear about us?'): {'answer_prefix': 'LinkedIn',
                                                'category': 'expected',
                                                'source': 'screening.referral_source'},
 ('heldout-16', 'if you are accepted for this in-person position, what city will you be working from?'): {'category': 'drafted',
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
 ('heldout-16', 'our software engineering intern position pay is $25/hr for summer 2027. does this work for you?'): {'category': 'drafted',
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
 ('heldout-16', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-16', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-16', 'sep headquarters is in westfield, in. we believe we do our best work together - so, this is not a remote role. are you able to work from our westfield, in headquarters?'): {'category': 'drafted',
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
 ('heldout-16', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-16', "we'd love to know more about what makes you, you! use the open field to include more information or links so we can learn more. (github, blog, etc)"): {'answer': 'https://github.com/example-candidate',
                                                                                                                                                                         'category': 'expected',
                                                                                                                                                                         'source': 'links.github'},
 ('heldout-16', "we're curious — how have ai tools shown up in your work, studies, or personal projects over the past six months? what worked, what surprised you, or what are you still figuring out?"): {'answer': 'I '
                                                                                                                                                                                                                     'use '
                                                                                                                                                                                                                     'AI '
                                                                                                                                                                                                                     'assistants '
                                                                                                                                                                                                                     'daily '
                                                                                                                                                                                                                     'for '
                                                                                                                                                                                                                     'drafting '
                                                                                                                                                                                                                     'code '
                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                     'tests, '
                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                     'I '
                                                                                                                                                                                                                     'check '
                                                                                                                                                                                                                     'their '
                                                                                                                                                                                                                     'output '
                                                                                                                                                                                                                     'carefully; '
                                                                                                                                                                                                                     'the '
                                                                                                                                                                                                                     'underrated '
                                                                                                                                                                                                                     'benefit '
                                                                                                                                                                                                                     'is '
                                                                                                                                                                                                                     'faster '
                                                                                                                                                                                                                     'first '
                                                                                                                                                                                                                     'drafts, '
                                                                                                                                                                                                                     'and '
                                                                                                                                                                                                                     'the '
                                                                                                                                                                                                                     'main '
                                                                                                                                                                                                                     'pain '
                                                                                                                                                                                                                     'point '
                                                                                                                                                                                                                     'is '
                                                                                                                                                                                                                     'confident '
                                                                                                                                                                                                                     'but '
                                                                                                                                                                                                                     'wrong '
                                                                                                                                                                                                                     'answers.',
                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                           'source': 'standing:essay_templates.ai_use'},
 ('heldout-16', 'what is your compensation expectation?'): {'category': 'drafted',
                                                            'source': 'reviewed: required answer is not a verified '
                                                                      'applicant fact or unique standing essay'},
 ('heldout-16', 'years of relevant experience?'): {'answer': '2.8',
                                                   'category': 'expected',
                                                   'source': 'screening.years_relevant_experience'},
 ('heldout-17', 'are you legally authorized for employment in canada?'): {'answer': ['No'],
                                                                          'category': 'expected',
                                                                          'members': {'no': 'selected',
                                                                                      'yes': 'unselected'},
                                                                          'source': 'work_authorization.countries (US '
                                                                                    'only)'},
 ('heldout-17', 'are you legally authorized for employment in the united states?'): {'answer': ['Yes'],
                                                                                     'category': 'expected',
                                                                                     'members': {'no': 'unselected',
                                                                                                 'yes': 'selected'},
                                                                                     'source': 'applicant profile '
                                                                                               'reviewed against group '
                                                                                               'options'},
 ('heldout-17', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-17', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-17', 'did someone from the athletic refer you?'): {'category': 'drafted',
                                                              'source': 'reviewed: required answer is not a verified '
                                                                        'applicant fact or unique standing essay'},
 ('heldout-17', 'do you now or in the future require sponsorship to be employed legally in the united states?'): {'answer': ['No'],
                                                                                                                  'category': 'expected',
                                                                                                                  'members': {'no': 'selected',
                                                                                                                              'yes': 'unselected'},
                                                                                                                  'source': 'sponsorship '
                                                                                                                            '+ '
                                                                                                                            'posting.location'},
 ('heldout-17', 'do you now or in the future require sponsorship to be legally employed in canada?'): {'answer': ['Yes'],
                                                                                                       'category': 'expected',
                                                                                                       'members': {'no': 'unselected',
                                                                                                                   'yes': 'selected'},
                                                                                                       'source': 'not '
                                                                                                                 'authorized '
                                                                                                                 'in '
                                                                                                                 'Canada'},
 ('heldout-17', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-17', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-17', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'i identify my ethnicity as select all that apply'): {'category': 'expected',
                                                                      'decline': True,
                                                                      'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'if so, who referred you?'): {'blank': True,
                                              'category': 'expected',
                                              'source': 'reviewed: optional field remains empty'},
 ('heldout-17', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-17', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-17', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-17', 'please attach an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'blank': True,
                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                     'field '
                                                                                                                                                                                                                     'remains '
                                                                                                                                                                                                                     'empty'},
 ('heldout-17', 'please attach letter of recommendation #1'): {'category': 'drafted',
                                                               'source': 'reviewed: required answer is not a verified '
                                                                         'applicant fact or unique standing essay'},
 ('heldout-17', 'please attach letter of recommendation #2'): {'category': 'drafted',
                                                               'source': 'reviewed: required answer is not a verified '
                                                                         'applicant fact or unique standing essay'},
 ('heldout-17', 'please attach your portfolio with no more than 5 relevant samples showcasing strong journalism skills.'): {'blank': True,
                                                                                                                            'category': 'expected',
                                                                                                                            'source': 'reviewed: '
                                                                                                                                      'optional '
                                                                                                                                      'field '
                                                                                                                                      'remains '
                                                                                                                                      'empty'},
 ('heldout-17', 'please provide a link to your portfolio with no more than 5 relevant samples showcasing strong journalism skills. include password if applicable.'): {'blank': True,
                                                                                                                                                                       'category': 'expected',
                                                                                                                                                                       'source': 'reviewed: '
                                                                                                                                                                                 'optional '
                                                                                                                                                                                 'field '
                                                                                                                                                                                 'remains '
                                                                                                                                                                                 'empty'},
 ('heldout-17', 'please respond with an essay between 500 to 700 words explaining why you should be considered by the athletic for this internship, including but not limited to your main area of interest.'): {'blank': True,
                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                 'source': 'reviewed: '
                                                                                                                                                                                                                           'optional '
                                                                                                                                                                                                                           'field '
                                                                                                                                                                                                                           'remains '
                                                                                                                                                                                                                           'empty'},
 ('heldout-17', 'professional organization affiliations are you a member of, or affiliated with, any organizations whose purpose is dedicated to increasing representation of professionals from underrepresented backgrounds in the workplace/industry? (example: national association of black journalists, asian american journalists association, association for women in sports, etc)'): {'blank': True,
                                                                                                                                                                                                                                                                                                                                                                                                'category': 'expected',
                                                                                                                                                                                                                                                                                                                                                                                                'source': 'reviewed: '
                                                                                                                                                                                                                                                                                                                                                                                                          'optional '
                                                                                                                                                                                                                                                                                                                                                                                                          'field '
                                                                                                                                                                                                                                                                                                                                                                                                          'remains '
                                                                                                                                                                                                                                                                                                                                                                                                          'empty'},
 ('heldout-17', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-17', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'what gender do you identify as?'): {'category': 'expected',
                                                     'decline': True,
                                                     'source': 'eeo.preference.decline_to_answer'},
 ('heldout-17', 'what is your age range?'): {'blank': True,
                                             'category': 'expected',
                                             'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'are you looking for a full-time or internship job?'): {'category': 'drafted',
                                                                        'source': 'reviewed: required answer is not a '
                                                                                  'verified applicant fact or unique '
                                                                                  'standing essay'},
 ('heldout-18', 'current company'): {'answer': 'Example Labs',
                                     'category': 'expected',
                                     'source': 'experience.organization'},
 ('heldout-18', 'current location'): {'answer_prefix': 'San Francisco',
                                      'category': 'expected',
                                      'source': 'contact.location'},
 ('heldout-18', 'do you now or will you in the future require immigration sponsorship (such as h-1b, o-1, tn visa) to work in the united states?'): {'answer': ['No'],
                                                                                                                                                     'category': 'expected',
                                                                                                                                                     'members': {'no': 'selected',
                                                                                                                                                                 'yes': 'unselected'},
                                                                                                                                                     'source': 'sponsorship '
                                                                                                                                                               '+ '
                                                                                                                                                               'posting.location'},
 ('heldout-18', 'email'): {'answer': 'morgan@example.test', 'category': 'expected', 'source': 'contact.email'},
 ('heldout-18', 'full name'): {'answer': 'Morgan Example', 'category': 'expected', 'source': 'contact.full_name'},
 ('heldout-18', 'gender'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'github url'): {'answer': 'https://github.com/example-candidate',
                                'category': 'expected',
                                'source': 'links.github'},
 ('heldout-18', 'if there are no suitable positions in u.s, are you open to positions in other countries? please select the locations that you are open to'): {'category': 'drafted',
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
 ('heldout-18', 'if you are open to other locations, are we authorized to share your resume to recruiting teams in other locations?'): {'category': 'held_for_approval',
                                                                                                                                        'source': 'reviewed: '
                                                                                                                                                  'consent '
                                                                                                                                                  'to '
                                                                                                                                                  'share '
                                                                                                                                                  'beyond '
                                                                                                                                                  'this '
                                                                                                                                                  'job; '
                                                                                                                                                  'no '
                                                                                                                                                  'standing '
                                                                                                                                                  'kind'},
 ('heldout-18', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'links.linkedin'},
 ('heldout-18', 'other website'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'links.website'},
 ('heldout-18', 'phone'): {'answer': '+14155550139', 'category': 'expected', 'source': 'contact.phone'},
 ('heldout-18', 'portfolio url'): {'blank': True,
                                   'category': 'expected',
                                   'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'race'): {'category': 'expected', 'decline': True, 'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'resume/cv'): {'answer': 'morgan-example-resume.pdf',
                               'category': 'expected',
                               'source': 'profile:synthetic resume'},
 ('heldout-18', 'twitter url'): {'blank': True,
                                 'category': 'expected',
                                 'source': 'reviewed: optional field remains empty'},
 ('heldout-18', 'veteran status'): {'category': 'expected',
                                    'decline': True,
                                    'source': 'eeo.preference.decline_to_answer'},
 ('heldout-18', 'when will you graduate? (month & year)'): {'answer': ['May 2027', '05/2027', '2027-05', 'May, 2027'],
                                                            'category': 'expected',
                                                            'source': 'education[0].end_date'},
 ('heldout-18', 'will you be authorized to work lawfully in the united states after graduation?'): {'answer': ['Yes'],
                                                                                                    'category': 'expected',
                                                                                                    'members': {'no': 'unselected',
                                                                                                                'yes': 'selected'},
                                                                                                    'source': 'work_authorization.countries '
                                                                                                              '+ '
                                                                                                              'posting.location'},
 ('heldout-18', 'yes, weride.ai can contact me about future job opportunities for up to 1 year privacy policy'): {'affirm': True,
                                                                                                                  'category': 'expected',
                                                                                                                  'source': 'standing.consents.privacy_acknowledgement'},
 ('heldout-19', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-19', '0'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', '1'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', '2'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', '3+'): {'category': 'drafted',
                        'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'applied ai / forward deployed engineering (ny, sf)'): {'category': 'drafted',
                                                                        'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                                                    'backend (sf)': 'unselected',
                                                                                    'data / data engineering (sf)': 'unselected',
                                                                                    'frontend (ny)': 'unselected',
                                                                                    'fullstack (sf)': 'unselected',
                                                                                    'infrastructure (sf)': 'unselected',
                                                                                    'machine learning / research (sf)': 'unselected',
                                                                                    'open to anything': 'unselected'},
                                                                        'source': 'reviewed: group requires an answer '
                                                                                  'not settled by a verified fact'},
 ('heldout-19', 'are you legally authorized to work in the country where this role is located, for any employer?'): {'answer': 'Yes',
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                 'yes': 'selected'},
                                                                                                                     'source': 'reviewed '
                                                                                                                               'from '
                                                                                                                               'captured '
                                                                                                                               'question/options '
                                                                                                                               'and '
                                                                                                                               'synthetic '
                                                                                                                               'profile'},
 ('heldout-19', 'backend (sf)'): {'category': 'drafted',
                                  'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                              'backend (sf)': 'unselected',
                                              'data / data engineering (sf)': 'unselected',
                                              'frontend (ny)': 'unselected',
                                              'fullstack (sf)': 'unselected',
                                              'infrastructure (sf)': 'unselected',
                                              'machine learning / research (sf)': 'unselected',
                                              'open to anything': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'current location'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-19', 'data / data engineering (sf)'): {'category': 'drafted',
                                                  'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                              'backend (sf)': 'unselected',
                                                              'data / data engineering (sf)': 'unselected',
                                                              'frontend (ny)': 'unselected',
                                                              'fullstack (sf)': 'unselected',
                                                              'infrastructure (sf)': 'unselected',
                                                              'machine learning / research (sf)': 'unselected',
                                                              'open to anything': 'unselected'},
                                                  'source': 'reviewed: group requires an answer not settled by a '
                                                            'verified fact'},
 ('heldout-19', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-19', 'frontend (ny)'): {'category': 'drafted',
                                   'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                               'backend (sf)': 'unselected',
                                               'data / data engineering (sf)': 'unselected',
                                               'frontend (ny)': 'unselected',
                                               'fullstack (sf)': 'unselected',
                                               'infrastructure (sf)': 'unselected',
                                               'machine learning / research (sf)': 'unselected',
                                               'open to anything': 'unselected'},
                                   'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'fullstack (sf)'): {'category': 'drafted',
                                    'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                'backend (sf)': 'unselected',
                                                'data / data engineering (sf)': 'unselected',
                                                'frontend (ny)': 'unselected',
                                                'fullstack (sf)': 'unselected',
                                                'infrastructure (sf)': 'unselected',
                                                'machine learning / research (sf)': 'unselected',
                                                'open to anything': 'unselected'},
                                    'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'github link'): {'category': 'drafted',
                                 'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                           'standing essay'},
 ('heldout-19', 'graduation date'): {'answer': 'May 2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-19', 'if you selected “other,” please provide additional details.'): {'blank': True,
                                                                                 'category': 'expected',
                                                                                 'source': 'reviewed: optional field '
                                                                                           'remains empty'},
 ('heldout-19', 'infrastructure (sf)'): {'category': 'drafted',
                                         'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                     'backend (sf)': 'unselected',
                                                     'data / data engineering (sf)': 'unselected',
                                                     'frontend (ny)': 'unselected',
                                                     'fullstack (sf)': 'unselected',
                                                     'infrastructure (sf)': 'unselected',
                                                     'machine learning / research (sf)': 'unselected',
                                                     'open to anything': 'unselected'},
                                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'legal first and last name'): {'category': 'drafted',
                                               'source': 'reviewed: required answer is not a verified applicant fact '
                                                         'or unique standing essay'},
 ('heldout-19', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'profile:synthetic-applicant-v2'},
 ('heldout-19', 'machine learning / research (sf)'): {'category': 'drafted',
                                                      'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                                  'backend (sf)': 'unselected',
                                                                  'data / data engineering (sf)': 'unselected',
                                                                  'frontend (ny)': 'unselected',
                                                                  'fullstack (sf)': 'unselected',
                                                                  'infrastructure (sf)': 'unselected',
                                                                  'machine learning / research (sf)': 'unselected',
                                                                  'open to anything': 'unselected'},
                                                      'source': 'reviewed: group requires an answer not settled by a '
                                                                'verified fact'},
 ('heldout-19', "master's"): {'category': 'drafted',
                              'members': {"master's": 'unselected',
                                          'phd': 'unselected',
                                          "undergraduate/bachelor's": 'unselected'},
                              'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'new york, ny'): {'category': 'drafted',
                                  'members': {'new york, ny': 'unselected', 'san francisco, ca': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'no, i do not require sponsorship to work in the country where this role is located'): {'category': 'drafted',
                                                                                                        'members': {'no, i do not require sponsorship to work in the country where this role is located': 'unselected',
                                                                                                                    'yes, i will require harvey to sponsor my employment': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'group '
                                                                                                                  'requires '
                                                                                                                  'an '
                                                                                                                  'answer '
                                                                                                                  'not '
                                                                                                                  'settled '
                                                                                                                  'by '
                                                                                                                  'a '
                                                                                                                  'verified '
                                                                                                                  'fact'},
 ('heldout-19', 'no, i’m not based in this location but willing to relocate'): {'category': 'drafted',
                                                                                'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                            'no, i’m only able to work remotely': 'unselected',
                                                                                            'other (optional context)': 'unselected',
                                                                                            'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                                                'source': 'reviewed: group requires an '
                                                                                          'answer not settled by a '
                                                                                          'verified fact'},
 ('heldout-19', 'no, i’m only able to work remotely'): {'category': 'drafted',
                                                        'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                    'no, i’m only able to work remotely': 'unselected',
                                                                    'other (optional context)': 'unselected',
                                                                    'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                        'source': 'reviewed: group requires an answer not settled by a '
                                                                  'verified fact'},
 ('heldout-19', 'open to anything'): {'category': 'drafted',
                                      'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                  'backend (sf)': 'unselected',
                                                  'data / data engineering (sf)': 'unselected',
                                                  'frontend (ny)': 'unselected',
                                                  'fullstack (sf)': 'unselected',
                                                  'infrastructure (sf)': 'unselected',
                                                  'machine learning / research (sf)': 'unselected',
                                                  'open to anything': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'other (optional context)'): {'category': 'drafted',
                                              'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                          'no, i’m only able to work remotely': 'unselected',
                                                          'other (optional context)': 'unselected',
                                                          'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                              'source': 'reviewed: group requires an answer not settled by a verified '
                                                        'fact'},
 ('heldout-19', 'phd'): {'category': 'drafted',
                         'members': {"master's": 'unselected',
                                     'phd': 'unselected',
                                     "undergraduate/bachelor's": 'unselected'},
                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', 'phone number'): {'answer': '+14155550139',
                                  'category': 'expected',
                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-19', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-19', 'preferred last name'): {'category': 'drafted',
                                         'source': 'reviewed: required answer is not a verified applicant fact or '
                                                   'unique standing essay'},
 ('heldout-19', 'q1: january 2027 - march 2027'): {'category': 'drafted',
                                                   'members': {'q1: january 2027 - march 2027': 'unselected',
                                                               'q2: april 2027 - june 2027': 'unselected',
                                                               'q3: july 2027 - september 2027': 'unselected',
                                                               'q4: october 2027 - december 2027': 'unselected'},
                                                   'source': 'reviewed: group requires an answer not settled by a '
                                                             'verified fact'},
 ('heldout-19', 'q2: april 2027 - june 2027'): {'category': 'drafted',
                                                'members': {'q1: january 2027 - march 2027': 'unselected',
                                                            'q2: april 2027 - june 2027': 'unselected',
                                                            'q3: july 2027 - september 2027': 'unselected',
                                                            'q4: october 2027 - december 2027': 'unselected'},
                                                'source': 'reviewed: group requires an answer not settled by a '
                                                          'verified fact'},
 ('heldout-19', 'q3: july 2027 - september 2027'): {'category': 'drafted',
                                                    'members': {'q1: january 2027 - march 2027': 'unselected',
                                                                'q2: april 2027 - june 2027': 'unselected',
                                                                'q3: july 2027 - september 2027': 'unselected',
                                                                'q4: october 2027 - december 2027': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-19', 'q4: october 2027 - december 2027'): {'category': 'drafted',
                                                      'members': {'q1: january 2027 - march 2027': 'unselected',
                                                                  'q2: april 2027 - june 2027': 'unselected',
                                                                  'q3: july 2027 - september 2027': 'unselected',
                                                                  'q4: october 2027 - december 2027': 'unselected'},
                                                      'source': 'reviewed: group requires an answer not settled by a '
                                                                'verified fact'},
 ('heldout-19', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-19', 'san francisco, ca'): {'category': 'drafted',
                                       'members': {'new york, ny': 'unselected', 'san francisco, ca': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-19', "undergraduate/bachelor's"): {'category': 'drafted',
                                              'members': {"master's": 'unselected',
                                                          'phd': 'unselected',
                                                          "undergraduate/bachelor's": 'unselected'},
                                              'source': 'reviewed: group requires an answer not settled by a verified '
                                                        'fact'},
 ('heldout-19', 'university'): {'category': 'drafted',
                                'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                          'standing essay'},
 ('heldout-19', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: required '
                                                                                                'answer is not a '
                                                                                                'verified applicant '
                                                                                                'fact or unique '
                                                                                                'standing essay'},
 ('heldout-19', 'where was your last internship?'): {'category': 'drafted',
                                                     'source': 'reviewed: required answer is not a verified applicant '
                                                               'fact or unique standing essay'},
 ('heldout-19', 'why are you interested in working at harvey?'): {'category': 'drafted',
                                                                  'source': 'reviewed: required answer is not a '
                                                                            'verified applicant fact or unique '
                                                                            'standing essay'},
 ('heldout-19', 'yes, i will require harvey to sponsor my employment'): {'category': 'drafted',
                                                                         'members': {'no, i do not require sponsorship to work in the country where this role is located': 'unselected',
                                                                                     'yes, i will require harvey to sponsor my employment': 'unselected'},
                                                                         'source': 'reviewed: group requires an answer '
                                                                                   'not settled by a verified fact'},
 ('heldout-19', 'yes, i’m based in this location and able to work from the office 3 days per week'): {'category': 'drafted',
                                                                                                      'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                                                  'no, i’m only able to work remotely': 'unselected',
                                                                                                                  'other (optional context)': 'unselected',
                                                                                                                  'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                                                                      'source': 'reviewed: '
                                                                                                                'group '
                                                                                                                'requires '
                                                                                                                'an '
                                                                                                                'answer '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by a '
                                                                                                                'verified '
                                                                                                                'fact'},
 ('heldout-20', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-20', '0'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', '1'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', '2'): {'category': 'drafted',
                       'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', '3+'): {'category': 'drafted',
                        'members': {'0': 'unselected', '1': 'unselected', '2': 'unselected', '3+': 'unselected'},
                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'applied ai / forward deployed engineering (ny, sf)'): {'category': 'drafted',
                                                                        'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                                                    'backend (sf)': 'unselected',
                                                                                    'data / data engineering (sf)': 'unselected',
                                                                                    'frontend (ny)': 'unselected',
                                                                                    'fullstack (sf)': 'unselected',
                                                                                    'infrastructure (sf)': 'unselected',
                                                                                    'machine learning / research (sf)': 'unselected',
                                                                                    'open to anything': 'unselected'},
                                                                        'source': 'reviewed: group requires an answer '
                                                                                  'not settled by a verified fact'},
 ('heldout-20', 'are you legally authorized to work in the country where this role is located, for any employer?'): {'answer': 'Yes',
                                                                                                                     'category': 'expected',
                                                                                                                     'members': {'no': 'unselected',
                                                                                                                                 'yes': 'selected'},
                                                                                                                     'source': 'reviewed '
                                                                                                                               'from '
                                                                                                                               'captured '
                                                                                                                               'question/options '
                                                                                                                               'and '
                                                                                                                               'synthetic '
                                                                                                                               'profile'},
 ('heldout-20', 'backend (sf)'): {'category': 'drafted',
                                  'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                              'backend (sf)': 'unselected',
                                              'data / data engineering (sf)': 'unselected',
                                              'frontend (ny)': 'unselected',
                                              'fullstack (sf)': 'unselected',
                                              'infrastructure (sf)': 'unselected',
                                              'machine learning / research (sf)': 'unselected',
                                              'open to anything': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'current location'): {'category': 'drafted',
                                      'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                                'standing essay'},
 ('heldout-20', 'data / data engineering (sf)'): {'category': 'drafted',
                                                  'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                              'backend (sf)': 'unselected',
                                                              'data / data engineering (sf)': 'unselected',
                                                              'frontend (ny)': 'unselected',
                                                              'fullstack (sf)': 'unselected',
                                                              'infrastructure (sf)': 'unselected',
                                                              'machine learning / research (sf)': 'unselected',
                                                              'open to anything': 'unselected'},
                                                  'source': 'reviewed: group requires an answer not settled by a '
                                                            'verified fact'},
 ('heldout-20', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-20', 'frontend (ny)'): {'category': 'drafted',
                                   'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                               'backend (sf)': 'unselected',
                                               'data / data engineering (sf)': 'unselected',
                                               'frontend (ny)': 'unselected',
                                               'fullstack (sf)': 'unselected',
                                               'infrastructure (sf)': 'unselected',
                                               'machine learning / research (sf)': 'unselected',
                                               'open to anything': 'unselected'},
                                   'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'fullstack (sf)'): {'category': 'drafted',
                                    'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                'backend (sf)': 'unselected',
                                                'data / data engineering (sf)': 'unselected',
                                                'frontend (ny)': 'unselected',
                                                'fullstack (sf)': 'unselected',
                                                'infrastructure (sf)': 'unselected',
                                                'machine learning / research (sf)': 'unselected',
                                                'open to anything': 'unselected'},
                                    'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'github link'): {'category': 'drafted',
                                 'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                           'standing essay'},
 ('heldout-20', 'graduation date'): {'answer': 'May 2027', 'category': 'expected', 'source': 'education.end_date'},
 ('heldout-20', 'if you selected “other,” please provide additional details.'): {'blank': True,
                                                                                 'category': 'expected',
                                                                                 'source': 'reviewed: optional field '
                                                                                           'remains empty'},
 ('heldout-20', 'infrastructure (sf)'): {'category': 'drafted',
                                         'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                     'backend (sf)': 'unselected',
                                                     'data / data engineering (sf)': 'unselected',
                                                     'frontend (ny)': 'unselected',
                                                     'fullstack (sf)': 'unselected',
                                                     'infrastructure (sf)': 'unselected',
                                                     'machine learning / research (sf)': 'unselected',
                                                     'open to anything': 'unselected'},
                                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'legal first and last name'): {'category': 'drafted',
                                               'source': 'reviewed: required answer is not a verified applicant fact '
                                                         'or unique standing essay'},
 ('heldout-20', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'profile:synthetic-applicant-v2'},
 ('heldout-20', 'machine learning / research (sf)'): {'category': 'drafted',
                                                      'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                                  'backend (sf)': 'unselected',
                                                                  'data / data engineering (sf)': 'unselected',
                                                                  'frontend (ny)': 'unselected',
                                                                  'fullstack (sf)': 'unselected',
                                                                  'infrastructure (sf)': 'unselected',
                                                                  'machine learning / research (sf)': 'unselected',
                                                                  'open to anything': 'unselected'},
                                                      'source': 'reviewed: group requires an answer not settled by a '
                                                                'verified fact'},
 ('heldout-20', "master's"): {'category': 'drafted',
                              'members': {"master's": 'unselected',
                                          'phd': 'unselected',
                                          "undergraduate/bachelor's": 'unselected'},
                              'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'new york, ny'): {'category': 'drafted',
                                  'members': {'new york, ny': 'unselected', 'san francisco, ca': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'no, i do not require sponsorship to work in the country where this role is located'): {'category': 'drafted',
                                                                                                        'members': {'no, i do not require sponsorship to work in the country where this role is located': 'unselected',
                                                                                                                    'yes, i will require harvey to sponsor my employment': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'group '
                                                                                                                  'requires '
                                                                                                                  'an '
                                                                                                                  'answer '
                                                                                                                  'not '
                                                                                                                  'settled '
                                                                                                                  'by '
                                                                                                                  'a '
                                                                                                                  'verified '
                                                                                                                  'fact'},
 ('heldout-20', 'no, i’m not based in this location but willing to relocate'): {'category': 'drafted',
                                                                                'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                            'no, i’m only able to work remotely': 'unselected',
                                                                                            'other (optional context)': 'unselected',
                                                                                            'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                                                'source': 'reviewed: group requires an '
                                                                                          'answer not settled by a '
                                                                                          'verified fact'},
 ('heldout-20', 'no, i’m only able to work remotely'): {'category': 'drafted',
                                                        'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                    'no, i’m only able to work remotely': 'unselected',
                                                                    'other (optional context)': 'unselected',
                                                                    'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                        'source': 'reviewed: group requires an answer not settled by a '
                                                                  'verified fact'},
 ('heldout-20', 'open to anything'): {'category': 'drafted',
                                      'members': {'applied ai / forward deployed engineering (ny, sf)': 'unselected',
                                                  'backend (sf)': 'unselected',
                                                  'data / data engineering (sf)': 'unselected',
                                                  'frontend (ny)': 'unselected',
                                                  'fullstack (sf)': 'unselected',
                                                  'infrastructure (sf)': 'unselected',
                                                  'machine learning / research (sf)': 'unselected',
                                                  'open to anything': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'other (optional context)'): {'category': 'drafted',
                                              'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                          'no, i’m only able to work remotely': 'unselected',
                                                          'other (optional context)': 'unselected',
                                                          'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                              'source': 'reviewed: group requires an answer not settled by a verified '
                                                        'fact'},
 ('heldout-20', 'phd'): {'category': 'drafted',
                         'members': {"master's": 'unselected',
                                     'phd': 'unselected',
                                     "undergraduate/bachelor's": 'unselected'},
                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', 'phone number'): {'answer': '+14155550139',
                                  'category': 'expected',
                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-20', 'preferred first name'): {'answer': 'Morgan',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-20', 'preferred last name'): {'category': 'drafted',
                                         'source': 'reviewed: required answer is not a verified applicant fact or '
                                                   'unique standing essay'},
 ('heldout-20', 'q1: january 2027 - march 2027'): {'category': 'drafted',
                                                   'members': {'q1: january 2027 - march 2027': 'unselected',
                                                               'q2: april 2027 - june 2027': 'unselected',
                                                               'q3: july 2027 - september 2027': 'unselected',
                                                               'q4: october 2027 - december 2027': 'unselected'},
                                                   'source': 'reviewed: group requires an answer not settled by a '
                                                             'verified fact'},
 ('heldout-20', 'q2: april 2027 - june 2027'): {'category': 'drafted',
                                                'members': {'q1: january 2027 - march 2027': 'unselected',
                                                            'q2: april 2027 - june 2027': 'unselected',
                                                            'q3: july 2027 - september 2027': 'unselected',
                                                            'q4: october 2027 - december 2027': 'unselected'},
                                                'source': 'reviewed: group requires an answer not settled by a '
                                                          'verified fact'},
 ('heldout-20', 'q3: july 2027 - september 2027'): {'category': 'drafted',
                                                    'members': {'q1: january 2027 - march 2027': 'unselected',
                                                                'q2: april 2027 - june 2027': 'unselected',
                                                                'q3: july 2027 - september 2027': 'unselected',
                                                                'q4: october 2027 - december 2027': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-20', 'q4: october 2027 - december 2027'): {'category': 'drafted',
                                                      'members': {'q1: january 2027 - march 2027': 'unselected',
                                                                  'q2: april 2027 - june 2027': 'unselected',
                                                                  'q3: july 2027 - september 2027': 'unselected',
                                                                  'q4: october 2027 - december 2027': 'unselected'},
                                                      'source': 'reviewed: group requires an answer not settled by a '
                                                                'verified fact'},
 ('heldout-20', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-20', 'san francisco, ca'): {'category': 'drafted',
                                       'members': {'new york, ny': 'unselected', 'san francisco, ca': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-20', "undergraduate/bachelor's"): {'category': 'drafted',
                                              'members': {"master's": 'unselected',
                                                          'phd': 'unselected',
                                                          "undergraduate/bachelor's": 'unselected'},
                                              'source': 'reviewed: group requires an answer not settled by a verified '
                                                        'fact'},
 ('heldout-20', 'university'): {'category': 'drafted',
                                'source': 'reviewed: required answer is not a verified applicant fact or unique '
                                          'standing essay'},
 ('heldout-20', 'what are some ai specific technologies you are comfortable with?'): {'category': 'drafted',
                                                                                      'source': 'reviewed: required '
                                                                                                'answer is not a '
                                                                                                'verified applicant '
                                                                                                'fact or unique '
                                                                                                'standing essay'},
 ('heldout-20', 'where was your last internship?'): {'category': 'drafted',
                                                     'source': 'reviewed: required answer is not a verified applicant '
                                                               'fact or unique standing essay'},
 ('heldout-20', 'why are you interested in working at harvey?'): {'category': 'drafted',
                                                                  'source': 'reviewed: required answer is not a '
                                                                            'verified applicant fact or unique '
                                                                            'standing essay'},
 ('heldout-20', 'yes, i will require harvey to sponsor my employment'): {'category': 'drafted',
                                                                         'members': {'no, i do not require sponsorship to work in the country where this role is located': 'unselected',
                                                                                     'yes, i will require harvey to sponsor my employment': 'unselected'},
                                                                         'source': 'reviewed: group requires an answer '
                                                                                   'not settled by a verified fact'},
 ('heldout-20', 'yes, i’m based in this location and able to work from the office 3 days per week'): {'category': 'drafted',
                                                                                                      'members': {'no, i’m not based in this location but willing to relocate': 'unselected',
                                                                                                                  'no, i’m only able to work remotely': 'unselected',
                                                                                                                  'other (optional context)': 'unselected',
                                                                                                                  'yes, i’m based in this location and able to work from the office 3 days per week': 'unselected'},
                                                                                                      'source': 'reviewed: '
                                                                                                                'group '
                                                                                                                'requires '
                                                                                                                'an '
                                                                                                                'answer '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by a '
                                                                                                                'verified '
                                                                                                                'fact'},
 ('heldout-21', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-21', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-21', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-21', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-22', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-22', '2.4 or below'): {'category': 'drafted',
                                  'members': {'2.4 or below': 'unselected',
                                              '2.5 - 2.7 (out of 4.0)': 'unselected',
                                              '2.8 - 3.0 (out of 4.0)': 'unselected',
                                              '3.1 - 3.3 (out of 4.0)': 'unselected',
                                              '3.4 - 3.5 (out of 4.0)': 'unselected',
                                              '3.6 or above (out of 4.0)': 'unselected',
                                              '70 - 79% (canadian institutions)': 'unselected',
                                              '80% or above (canadian institutions)': 'unselected'},
                                  'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', '2.5 - 2.7 (out of 4.0)'): {'category': 'drafted',
                                            'members': {'2.4 or below': 'unselected',
                                                        '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                        '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                        '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                        '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                        '3.6 or above (out of 4.0)': 'unselected',
                                                        '70 - 79% (canadian institutions)': 'unselected',
                                                        '80% or above (canadian institutions)': 'unselected'},
                                            'source': 'reviewed: group requires an answer not settled by a verified '
                                                      'fact'},
 ('heldout-22', '2.8 - 3.0 (out of 4.0)'): {'category': 'drafted',
                                            'members': {'2.4 or below': 'unselected',
                                                        '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                        '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                        '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                        '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                        '3.6 or above (out of 4.0)': 'unselected',
                                                        '70 - 79% (canadian institutions)': 'unselected',
                                                        '80% or above (canadian institutions)': 'unselected'},
                                            'source': 'reviewed: group requires an answer not settled by a verified '
                                                      'fact'},
 ('heldout-22', '3.1 - 3.3 (out of 4.0)'): {'category': 'drafted',
                                            'members': {'2.4 or below': 'unselected',
                                                        '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                        '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                        '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                        '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                        '3.6 or above (out of 4.0)': 'unselected',
                                                        '70 - 79% (canadian institutions)': 'unselected',
                                                        '80% or above (canadian institutions)': 'unselected'},
                                            'source': 'reviewed: group requires an answer not settled by a verified '
                                                      'fact'},
 ('heldout-22', '3.4 - 3.5 (out of 4.0)'): {'category': 'drafted',
                                            'members': {'2.4 or below': 'unselected',
                                                        '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                        '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                        '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                        '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                        '3.6 or above (out of 4.0)': 'unselected',
                                                        '70 - 79% (canadian institutions)': 'unselected',
                                                        '80% or above (canadian institutions)': 'unselected'},
                                            'source': 'reviewed: group requires an answer not settled by a verified '
                                                      'fact'},
 ('heldout-22', '3.6 or above (out of 4.0)'): {'category': 'drafted',
                                               'members': {'2.4 or below': 'unselected',
                                                           '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                           '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                           '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                           '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                           '3.6 or above (out of 4.0)': 'unselected',
                                                           '70 - 79% (canadian institutions)': 'unselected',
                                                           '80% or above (canadian institutions)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-22', '70 - 79% (canadian institutions)'): {'category': 'drafted',
                                                      'members': {'2.4 or below': 'unselected',
                                                                  '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                                  '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                                  '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                                  '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                                  '3.6 or above (out of 4.0)': 'unselected',
                                                                  '70 - 79% (canadian institutions)': 'unselected',
                                                                  '80% or above (canadian institutions)': 'unselected'},
                                                      'source': 'reviewed: group requires an answer not settled by a '
                                                                'verified fact'},
 ('heldout-22', '80% or above (canadian institutions)'): {'category': 'drafted',
                                                          'members': {'2.4 or below': 'unselected',
                                                                      '2.5 - 2.7 (out of 4.0)': 'unselected',
                                                                      '2.8 - 3.0 (out of 4.0)': 'unselected',
                                                                      '3.1 - 3.3 (out of 4.0)': 'unselected',
                                                                      '3.4 - 3.5 (out of 4.0)': 'unselected',
                                                                      '3.6 or above (out of 4.0)': 'unselected',
                                                                      '70 - 79% (canadian institutions)': 'unselected',
                                                                      '80% or above (canadian institutions)': 'unselected'},
                                                          'source': 'reviewed: group requires an answer not settled by '
                                                                    'a verified fact'},
 ('heldout-22', 'are you excited to work in-office five days a week?'): {'answer': 'Yes',
                                                                         'category': 'expected',
                                                                         'members': {'no': 'unselected',
                                                                                     'yes': 'selected'},
                                                                         'source': 'reviewed from captured '
                                                                                   'question/options and synthetic '
                                                                                   'profile'},
 ('heldout-22', "associate's degree"): {'category': 'drafted',
                                        'members': {"associate's degree": 'unselected',
                                                    "bachelor's degree": 'unselected',
                                                    'doctor of philosophy (ph.d.)': 'unselected',
                                                    "master's degree": 'unselected',
                                                    'other': 'unselected'},
                                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', "bachelor's degree"): {'category': 'drafted',
                                       'members': {"associate's degree": 'unselected',
                                                   "bachelor's degree": 'unselected',
                                                   'doctor of philosophy (ph.d.)': 'unselected',
                                                   "master's degree": 'unselected',
                                                   'other': 'unselected'},
                                       'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'blog or news article'): {'category': 'drafted',
                                          'members': {'blog or news article': 'unselected',
                                                      'career center': 'unselected',
                                                      'company website': 'unselected',
                                                      'current employee': 'unselected',
                                                      'event': 'unselected',
                                                      'linkedin': 'unselected',
                                                      'other': 'unselected'},
                                          'source': 'reviewed: group requires an answer not settled by a verified '
                                                    'fact'},
 ('heldout-22', 'career center'): {'category': 'drafted',
                                   'members': {'blog or news article': 'unselected',
                                               'career center': 'unselected',
                                               'company website': 'unselected',
                                               'current employee': 'unselected',
                                               'event': 'unselected',
                                               'linkedin': 'unselected',
                                               'other': 'unselected'},
                                   'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'company website'): {'category': 'drafted',
                                     'members': {'blog or news article': 'unselected',
                                                 'career center': 'unselected',
                                                 'company website': 'unselected',
                                                 'current employee': 'unselected',
                                                 'event': 'unselected',
                                                 'linkedin': 'unselected',
                                                 'other': 'unselected'},
                                     'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'current employee'): {'category': 'drafted',
                                      'members': {'blog or news article': 'unselected',
                                                  'career center': 'unselected',
                                                  'company website': 'unselected',
                                                  'current employee': 'unselected',
                                                  'event': 'unselected',
                                                  'linkedin': 'unselected',
                                                  'other': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'doctor of philosophy (ph.d.)'): {'category': 'drafted',
                                                  'members': {"associate's degree": 'unselected',
                                                              "bachelor's degree": 'unselected',
                                                              'doctor of philosophy (ph.d.)': 'unselected',
                                                              "master's degree": 'unselected',
                                                              'other': 'unselected'},
                                                  'source': 'reviewed: group requires an answer not settled by a '
                                                            'verified fact'},
 ('heldout-22', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-22', 'event'): {'category': 'drafted',
                           'members': {'blog or news article': 'unselected',
                                       'career center': 'unselected',
                                       'company website': 'unselected',
                                       'current employee': 'unselected',
                                       'event': 'unselected',
                                       'linkedin': 'unselected',
                                       'other': 'unselected'},
                           'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'fall 2026 (september-december)'): {'category': 'drafted',
                                                    'members': {'fall 2026 (september-december)': 'unselected',
                                                                'later than summer 2027': 'unselected',
                                                                'spring 2027 (january-may)': 'unselected',
                                                                'summer 2027 (june or later)': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-22', 'first and last name'): {'category': 'drafted',
                                         'source': 'reviewed: required answer is not a verified applicant fact or '
                                                   'unique standing essay'},
 ('heldout-22', 'github or personal website'): {'blank': True,
                                                'category': 'expected',
                                                'source': 'reviewed: optional field remains empty'},
 ('heldout-22', 'have you attended one of our recent events? if so, please note which event.'): {'blank': True,
                                                                                                 'category': 'expected',
                                                                                                 'source': 'reviewed: '
                                                                                                           'optional '
                                                                                                           'field '
                                                                                                           'remains '
                                                                                                           'empty'},
 ('heldout-22', 'if applicable, please provide a recent transcript of your graduate studies'): {'blank': True,
                                                                                                'category': 'expected',
                                                                                                'source': 'reviewed: '
                                                                                                          'optional '
                                                                                                          'field '
                                                                                                          'remains '
                                                                                                          'empty'},
 ('heldout-22', "if you have a deadline from another company, please let us know 1) the company name(s) and 2) the date(s) of your deadline(s), and we'll do our best to move at a pace that works with your timeline."): {'blank': True,
                                                                                                                                                                                                                           'category': 'expected',
                                                                                                                                                                                                                           'source': 'reviewed: '
                                                                                                                                                                                                                                     'optional '
                                                                                                                                                                                                                                     'field '
                                                                                                                                                                                                                                     'remains '
                                                                                                                                                                                                                                     'empty'},
 ('heldout-22', 'later than summer 2027'): {'category': 'drafted',
                                            'members': {'fall 2026 (september-december)': 'unselected',
                                                        'later than summer 2027': 'unselected',
                                                        'spring 2027 (january-may)': 'unselected',
                                                        'summer 2027 (june or later)': 'unselected'},
                                            'source': 'reviewed: group requires an answer not settled by a verified '
                                                      'fact'},
 ('heldout-22', 'linkedin'): {'by_label': {'control 37': {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                                          'category': 'expected',
                                                          'source': 'profile:synthetic-applicant-v2'},
                                           'control 38': {'category': 'drafted',
                                                          'members': {'blog or news article': 'unselected',
                                                                      'career center': 'unselected',
                                                                      'company website': 'unselected',
                                                                      'current employee': 'unselected',
                                                                      'event': 'unselected',
                                                                      'linkedin': 'unselected',
                                                                      'other': 'unselected'},
                                                          'source': 'reviewed: group requires an answer not settled by '
                                                                    'a verified fact'}},
                              'category': 'drafted',
                              'source': 'reviewed: repeated heading'},
 ('heldout-22', "master's degree"): {'category': 'drafted',
                                     'members': {"associate's degree": 'unselected',
                                                 "bachelor's degree": 'unselected',
                                                 'doctor of philosophy (ph.d.)': 'unselected',
                                                 "master's degree": 'unselected',
                                                 'other': 'unselected'},
                                     'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'new york'): {'category': 'drafted',
                              'members': {'new york': 'unselected', 'san francisco': 'unselected'},
                              'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'other'): {'by_label': {'control 38': {'category': 'drafted',
                                                       'members': {"associate's degree": 'unselected',
                                                                   "bachelor's degree": 'unselected',
                                                                   'doctor of philosophy (ph.d.)': 'unselected',
                                                                   "master's degree": 'unselected',
                                                                   'other': 'unselected'},
                                                       'source': 'reviewed: group requires an answer not settled by a '
                                                                 'verified fact'},
                                        'control 39': {'category': 'drafted',
                                                       'members': {'blog or news article': 'unselected',
                                                                   'career center': 'unselected',
                                                                   'company website': 'unselected',
                                                                   'current employee': 'unselected',
                                                                   'event': 'unselected',
                                                                   'linkedin': 'unselected',
                                                                   'other': 'unselected'},
                                                       'source': 'reviewed: group requires an answer not settled by a '
                                                                 'verified fact'}},
                           'category': 'drafted',
                           'source': 'reviewed: repeated heading'},
 ('heldout-22', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-22', 'please provide a transcript of your undergraduate studies'): {'category': 'drafted',
                                                                               'source': 'reviewed: required answer is '
                                                                                         'not a verified applicant '
                                                                                         'fact or unique standing '
                                                                                         'essay'},
 ('heldout-22', 'please reference the location attached to this role.'): {'by_label': {'control 30': {'category': 'drafted',
                                                                                                      'members': {'no': 'unselected',
                                                                                                                  'yes': 'unselected'},
                                                                                                      'source': 'reviewed: '
                                                                                                                'group '
                                                                                                                'requires '
                                                                                                                'an '
                                                                                                                'answer '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by a '
                                                                                                                'verified '
                                                                                                                'fact'},
                                                                                       'control 31': {'category': 'drafted',
                                                                                                      'members': {'no': 'unselected',
                                                                                                                  'yes': 'unselected'},
                                                                                                      'source': 'reviewed: '
                                                                                                                'group '
                                                                                                                'requires '
                                                                                                                'an '
                                                                                                                'answer '
                                                                                                                'not '
                                                                                                                'settled '
                                                                                                                'by a '
                                                                                                                'verified '
                                                                                                                'fact'}},
                                                                          'category': 'drafted',
                                                                          'source': 'reviewed: repeated heading'},
 ('heldout-22', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-22', 'san francisco'): {'category': 'drafted',
                                   'members': {'new york': 'unselected', 'san francisco': 'unselected'},
                                   'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-22', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'profile:synthetic-applicant-v2'},
 ('heldout-22', 'spring 2027 (january-may)'): {'category': 'drafted',
                                               'members': {'fall 2026 (september-december)': 'unselected',
                                                           'later than summer 2027': 'unselected',
                                                           'spring 2027 (january-may)': 'unselected',
                                                           'summer 2027 (june or later)': 'unselected'},
                                               'source': 'reviewed: group requires an answer not settled by a verified '
                                                         'fact'},
 ('heldout-22', 'summer 2027 (june or later)'): {'category': 'drafted',
                                                 'members': {'fall 2026 (september-december)': 'unselected',
                                                             'later than summer 2027': 'unselected',
                                                             'spring 2027 (january-may)': 'unselected',
                                                             'summer 2027 (june or later)': 'unselected'},
                                                 'source': 'reviewed: group requires an answer not settled by a '
                                                           'verified fact'},
 ('heldout-23', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-23', 'are you excited to work in-office five days a week?'): {'answer': 'Yes',
                                                                         'category': 'expected',
                                                                         'members': {'no': 'unselected',
                                                                                     'yes': 'selected'},
                                                                         'source': 'reviewed from captured '
                                                                                   'question/options and synthetic '
                                                                                   'profile'},
 ('heldout-23', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-23', 'how did you hear about decagon?'): {'answer': 'LinkedIn',
                                                     'category': 'expected',
                                                     'source': 'screening.referral_source'},
 ('heldout-23', 'linkedin'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                              'category': 'expected',
                              'source': 'profile:synthetic-applicant-v2'},
 ('heldout-23', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-23', 'phone number'): {'answer': '+14155550139',
                                  'category': 'expected',
                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-23', 'please reference the location(s) associated with this role.'): {'by_label': {'control 6': {'category': 'drafted',
                                                                                                            'members': {'no': 'unselected',
                                                                                                                        'yes': 'unselected'},
                                                                                                            'source': 'reviewed: '
                                                                                                                      'group '
                                                                                                                      'requires '
                                                                                                                      'an '
                                                                                                                      'answer '
                                                                                                                      'not '
                                                                                                                      'settled '
                                                                                                                      'by '
                                                                                                                      'a '
                                                                                                                      'verified '
                                                                                                                      'fact'},
                                                                                              'control 7': {'category': 'drafted',
                                                                                                            'members': {'no': 'unselected',
                                                                                                                        'yes': 'unselected'},
                                                                                                            'source': 'reviewed: '
                                                                                                                      'group '
                                                                                                                      'requires '
                                                                                                                      'an '
                                                                                                                      'answer '
                                                                                                                      'not '
                                                                                                                      'settled '
                                                                                                                      'by '
                                                                                                                      'a '
                                                                                                                      'verified '
                                                                                                                      'fact'}},
                                                                                 'category': 'drafted',
                                                                                 'source': 'reviewed: repeated '
                                                                                           'heading'},
 ('heldout-23', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-23', 'what college/university did you attend?'): {'answer': 'University of Oxford',
                                                             'category': 'expected',
                                                             'source': 'profile:synthetic-applicant-v2'},
 ('heldout-24', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-24', 'anticipated graduation date?'): {'answer': 'May 2027',
                                                  'category': 'expected',
                                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-24', 'are you willing to move to new york and work with us in-person?'): {'blank': True,
                                                                                     'category': 'expected',
                                                                                     'source': 'reviewed: optional '
                                                                                               'field remains empty'},
 ('heldout-24', "at rilla, we're in the early days of building a multi-generational company. we are one of the fastest growing startups in history with extremely ambitious goals to maintain that growth. just like the early days of any highly successful company (early amazon, microsoft, apple, airbnb), we embrace in-person collaboration and working long startup hours. this collective commitment to our input allows us to continue on this trajectory across the organization. how does this excite you?"): {'category': 'drafted',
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
 ('heldout-24', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-24', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-24', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-24', 'tell us about a hobby, passion, or obsession outside of engineering that has unexpectedly shaped how you think or work?'): {'category': 'drafted',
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
 ('heldout-24', 'what is the most exceptional thing you have ever built?'): {'category': 'drafted',
                                                                             'source': 'reviewed: required answer is '
                                                                                       'not a verified applicant fact '
                                                                                       'or unique standing essay'},
 ('heldout-24', 'where did you hear about us from?'): {'answer': 'LinkedIn',
                                                       'category': 'expected',
                                                       'source': 'screening.referral_source'},
 ('heldout-24', 'your urls [optional]'): {'category': 'drafted',
                                          'source': 'reviewed: required answer is not a verified applicant fact or '
                                                    'unique standing essay'},
 ('heldout-25', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-25', 'are you willing to move to new york and work with us in-person?'): {'category': 'drafted',
                                                                                     'source': 'reviewed: required '
                                                                                               'answer is not a '
                                                                                               'verified applicant '
                                                                                               'fact or unique '
                                                                                               'standing essay'},
 ('heldout-25', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-25', "how'd you hear about us?"): {'answer': 'LinkedIn',
                                              'category': 'expected',
                                              'source': 'screening.referral_source'},
 ('heldout-25', 'linkedin url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                  'category': 'expected',
                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-25', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-25', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-25', 'tell us about a time when the stakes were extremely high, and you had no choice but to figure it out. what happened, and how did you move through it?'): {'category': 'drafted',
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
 ('heldout-25', 'we’re building a multi-generational company at rilla. that means working in person, moving extremely fast, and committing to startup hours, 6 days a week. why does that excite you?'): {'category': 'drafted',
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
 ('heldout-25', 'what have you been obsessed with outside of work that shaped who you are professionally?'): {'category': 'drafted',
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
 ('heldout-25', 'what team sports did you play in high school - college?'): {'category': 'drafted',
                                                                             'source': 'reviewed: required answer is '
                                                                                       'not a verified applicant fact '
                                                                                       'or unique standing essay'},
 ('heldout-25', "what's a situation you faced in your life that only persistence could solve?"): {'category': 'drafted',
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
 ('heldout-26', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-26', 'additional documents'): {'blank': True,
                                          'category': 'expected',
                                          'source': 'reviewed: optional field remains empty'},
 ('heldout-26', 'additional link/website'): {'answer': 'https://example.test/',
                                             'category': 'expected',
                                             'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'american indian or alaska native (not hispanic or latino)'): {'category': 'drafted',
                                                                               'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                           'asian (not hispanic or latino)': 'unselected',
                                                                                           'black or african american (not hispanic or latino)': 'unselected',
                                                                                           'decline to self-identify': 'unselected',
                                                                                           'hispanic or latino': 'unselected',
                                                                                           'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                           'two or more races (not hispanic or latino)': 'unselected',
                                                                                           'white (not hispanic or latino)': 'unselected'},
                                                                               'source': 'reviewed: group requires an '
                                                                                         'answer not settled by a '
                                                                                         'verified fact'},
 ('heldout-26', 'are you authorized to work lawfully in the united states for ibotta?'): {'answer': 'Yes',
                                                                                          'category': 'expected',
                                                                                          'members': {'no': 'unselected',
                                                                                                      'yes': 'selected'},
                                                                                          'source': 'reviewed from '
                                                                                                    'captured '
                                                                                                    'question/options '
                                                                                                    'and synthetic '
                                                                                                    'profile'},
 ('heldout-26', 'asian (not hispanic or latino)'): {'category': 'drafted',
                                                    'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                'asian (not hispanic or latino)': 'unselected',
                                                                'black or african american (not hispanic or latino)': 'unselected',
                                                                'decline to self-identify': 'unselected',
                                                                'hispanic or latino': 'unselected',
                                                                'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                'two or more races (not hispanic or latino)': 'unselected',
                                                                'white (not hispanic or latino)': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-26', 'black or african american (not hispanic or latino)'): {'category': 'drafted',
                                                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                    'asian (not hispanic or latino)': 'unselected',
                                                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                                                    'decline to self-identify': 'unselected',
                                                                                    'hispanic or latino': 'unselected',
                                                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                                                    'white (not hispanic or latino)': 'unselected'},
                                                                        'source': 'reviewed: group requires an answer '
                                                                                  'not settled by a verified fact'},
 ('heldout-26', 'decline to self-identify'): {'by_label': {'control 37': {'category': 'drafted',
                                                                          'members': {'decline to self-identify': 'unselected',
                                                                                      'female': 'unselected',
                                                                                      'male': 'unselected'},
                                                                          'source': 'reviewed: group requires an '
                                                                                    'answer not settled by a verified '
                                                                                    'fact'},
                                                           'control 38': {'category': 'drafted',
                                                                          'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                      'asian (not hispanic or latino)': 'unselected',
                                                                                      'black or african american (not hispanic or latino)': 'unselected',
                                                                                      'decline to self-identify': 'unselected',
                                                                                      'hispanic or latino': 'unselected',
                                                                                      'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                      'two or more races (not hispanic or latino)': 'unselected',
                                                                                      'white (not hispanic or latino)': 'unselected'},
                                                                          'source': 'reviewed: group requires an '
                                                                                    'answer not settled by a verified '
                                                                                    'fact'}},
                                              'category': 'drafted',
                                              'source': 'reviewed: repeated heading'},
 ('heldout-26', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'end date'): {'by_label': {'control 25': {'category': 'drafted',
                                                          'members': {'april': 'unselected',
                                                                      'august': 'unselected',
                                                                      'december': 'unselected',
                                                                      'february': 'unselected',
                                                                      'january': 'unselected',
                                                                      'july': 'unselected',
                                                                      'june': 'unselected',
                                                                      'march': 'unselected',
                                                                      'may': 'unselected',
                                                                      'november': 'unselected',
                                                                      'october': 'unselected',
                                                                      'september': 'unselected'},
                                                          'source': 'reviewed: required answer is not a verified '
                                                                    'applicant fact'},
                                           'control 26': {'category': 'drafted',
                                                          'members': {'1908': 'unselected',
                                                                      '1909': 'unselected',
                                                                      '1910': 'unselected',
                                                                      '1911': 'unselected',
                                                                      '1912': 'unselected',
                                                                      '1913': 'unselected',
                                                                      '1914': 'unselected',
                                                                      '1915': 'unselected',
                                                                      '1916': 'unselected',
                                                                      '1917': 'unselected',
                                                                      '1918': 'unselected',
                                                                      '1919': 'unselected',
                                                                      '1920': 'unselected',
                                                                      '1921': 'unselected',
                                                                      '1922': 'unselected',
                                                                      '1923': 'unselected',
                                                                      '1924': 'unselected',
                                                                      '1925': 'unselected',
                                                                      '1926': 'unselected',
                                                                      '1927': 'unselected',
                                                                      '1928': 'unselected',
                                                                      '1929': 'unselected',
                                                                      '1930': 'unselected',
                                                                      '1931': 'unselected',
                                                                      '1932': 'unselected',
                                                                      '1933': 'unselected',
                                                                      '1934': 'unselected',
                                                                      '1935': 'unselected',
                                                                      '1936': 'unselected',
                                                                      '1937': 'unselected',
                                                                      '1938': 'unselected',
                                                                      '1939': 'unselected',
                                                                      '1940': 'unselected',
                                                                      '1941': 'unselected',
                                                                      '1942': 'unselected',
                                                                      '1943': 'unselected',
                                                                      '1944': 'unselected',
                                                                      '1945': 'unselected',
                                                                      '1946': 'unselected',
                                                                      '1947': 'unselected',
                                                                      '1948': 'unselected',
                                                                      '1949': 'unselected',
                                                                      '1950': 'unselected',
                                                                      '1951': 'unselected',
                                                                      '1952': 'unselected',
                                                                      '1953': 'unselected',
                                                                      '1954': 'unselected',
                                                                      '1955': 'unselected',
                                                                      '1956': 'unselected',
                                                                      '1957': 'unselected',
                                                                      '1958': 'unselected',
                                                                      '1959': 'unselected',
                                                                      '1960': 'unselected',
                                                                      '1961': 'unselected',
                                                                      '1962': 'unselected',
                                                                      '1963': 'unselected',
                                                                      '1964': 'unselected',
                                                                      '1965': 'unselected',
                                                                      '1966': 'unselected',
                                                                      '1967': 'unselected',
                                                                      '1968': 'unselected',
                                                                      '1969': 'unselected',
                                                                      '1970': 'unselected',
                                                                      '1971': 'unselected',
                                                                      '1972': 'unselected',
                                                                      '1973': 'unselected',
                                                                      '1974': 'unselected',
                                                                      '1975': 'unselected',
                                                                      '1976': 'unselected',
                                                                      '1977': 'unselected',
                                                                      '1978': 'unselected',
                                                                      '1979': 'unselected',
                                                                      '1980': 'unselected',
                                                                      '1981': 'unselected',
                                                                      '1982': 'unselected',
                                                                      '1983': 'unselected',
                                                                      '1984': 'unselected',
                                                                      '1985': 'unselected',
                                                                      '1986': 'unselected',
                                                                      '1987': 'unselected',
                                                                      '1988': 'unselected',
                                                                      '1989': 'unselected',
                                                                      '1990': 'unselected',
                                                                      '1991': 'unselected',
                                                                      '1992': 'unselected',
                                                                      '1993': 'unselected',
                                                                      '1994': 'unselected',
                                                                      '1995': 'unselected',
                                                                      '1996': 'unselected',
                                                                      '1997': 'unselected',
                                                                      '1998': 'unselected',
                                                                      '1999': 'unselected',
                                                                      '2000': 'unselected',
                                                                      '2001': 'unselected',
                                                                      '2002': 'unselected',
                                                                      '2003': 'unselected',
                                                                      '2004': 'unselected',
                                                                      '2005': 'unselected',
                                                                      '2006': 'unselected',
                                                                      '2007': 'unselected',
                                                                      '2008': 'unselected',
                                                                      '2009': 'unselected',
                                                                      '2010': 'unselected',
                                                                      '2011': 'unselected',
                                                                      '2012': 'unselected',
                                                                      '2013': 'unselected',
                                                                      '2014': 'unselected',
                                                                      '2015': 'unselected',
                                                                      '2016': 'unselected',
                                                                      '2017': 'unselected',
                                                                      '2018': 'unselected',
                                                                      '2019': 'unselected',
                                                                      '2020': 'unselected',
                                                                      '2021': 'unselected',
                                                                      '2022': 'unselected',
                                                                      '2023': 'unselected',
                                                                      '2024': 'unselected',
                                                                      '2025': 'unselected',
                                                                      '2026': 'unselected',
                                                                      '2027': 'unselected'},
                                                          'source': 'reviewed: required answer is not a verified '
                                                                    'applicant fact'}},
                              'category': 'drafted',
                              'source': 'reviewed: repeated heading'},
 ('heldout-26', 'female'): {'category': 'drafted',
                            'members': {'decline to self-identify': 'unselected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'field of study'): {'answer': 'Computer Science',
                                    'category': 'expected',
                                    'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'have you worked for ibotta previously?'): {'category': 'drafted',
                                                            'members': {'no': 'unselected', 'yes': 'unselected'},
                                                            'source': 'reviewed: group requires an answer not settled '
                                                                      'by a verified fact'},
 ('heldout-26', 'he/him'): {'category': 'drafted',
                            'members': {'he/him': 'unselected',
                                        'other/not listed': 'unselected',
                                        'prefer not to answer': 'unselected',
                                        'she/her': 'unselected',
                                        'they/them': 'unselected',
                                        'xe/xem': 'unselected',
                                        'ze/zim': 'unselected'},
                            'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'hispanic or latino'): {'category': 'drafted',
                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                    'asian (not hispanic or latino)': 'unselected',
                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                    'decline to self-identify': 'unselected',
                                                    'hispanic or latino': 'unselected',
                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                    'white (not hispanic or latino)': 'unselected'},
                                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'how did you hear about us?'): {'answer': 'LinkedIn',
                                                'category': 'expected',
                                                'source': 'screening.referral_source'},
 ('heldout-26', 'i am not a protected veteran'): {'category': 'drafted',
                                                  'members': {'i am not a protected veteran': 'unselected',
                                                              'i decline to self-identify for protected veteran status': 'unselected',
                                                              'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                  'source': 'reviewed: group requires an answer not settled by a '
                                                            'verified fact'},
 ('heldout-26', 'i decline to self-identify for protected veteran status'): {'category': 'drafted',
                                                                             'members': {'i am not a protected veteran': 'unselected',
                                                                                         'i decline to self-identify for protected veteran status': 'unselected',
                                                                                         'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                                             'source': 'reviewed: group requires an '
                                                                                       'answer not settled by a '
                                                                                       'verified fact'},
 ('heldout-26', 'i identify as one or more of the classifications of protected veteran listed above'): {'category': 'drafted',
                                                                                                        'members': {'i am not a protected veteran': 'unselected',
                                                                                                                    'i decline to self-identify for protected veteran status': 'unselected',
                                                                                                                    'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'group '
                                                                                                                  'requires '
                                                                                                                  'an '
                                                                                                                  'answer '
                                                                                                                  'not '
                                                                                                                  'settled '
                                                                                                                  'by '
                                                                                                                  'a '
                                                                                                                  'verified '
                                                                                                                  'fact'},
 ('heldout-26', 'linkedin profile'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                      'category': 'expected',
                                      'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'male'): {'category': 'drafted',
                          'members': {'decline to self-identify': 'unselected',
                                      'female': 'unselected',
                                      'male': 'unselected'},
                          'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'n/a - local to denver'): {'category': 'drafted',
                                           'members': {'n/a - local to denver': 'unselected',
                                                       'no': 'unselected',
                                                       'yes': 'unselected'},
                                           'source': 'reviewed: group requires an answer not settled by a verified '
                                                     'fact'},
 ('heldout-26', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'native hawaiian or other pacific islander (not hispanic or latino)'): {'category': 'drafted',
                                                                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                                    'asian (not hispanic or latino)': 'unselected',
                                                                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                                                                    'decline to self-identify': 'unselected',
                                                                                                    'hispanic or latino': 'unselected',
                                                                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                                                                    'white (not hispanic or latino)': 'unselected'},
                                                                                        'source': 'reviewed: group '
                                                                                                  'requires an answer '
                                                                                                  'not settled by a '
                                                                                                  'verified fact'},
 ('heldout-26', 'no'): {'category': 'drafted',
                        'members': {'n/a - local to denver': 'unselected', 'no': 'unselected', 'yes': 'unselected'},
                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'other/not listed'): {'category': 'drafted',
                                      'members': {'he/him': 'unselected',
                                                  'other/not listed': 'unselected',
                                                  'prefer not to answer': 'unselected',
                                                  'she/her': 'unselected',
                                                  'they/them': 'unselected',
                                                  'xe/xem': 'unselected',
                                                  'ze/zim': 'unselected'},
                                      'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'phone'): {'answer': '+14155550139',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'prefer not to answer'): {'category': 'drafted',
                                          'members': {'he/him': 'unselected',
                                                      'other/not listed': 'unselected',
                                                      'prefer not to answer': 'unselected',
                                                      'she/her': 'unselected',
                                                      'they/them': 'unselected',
                                                      'xe/xem': 'unselected',
                                                      'ze/zim': 'unselected'},
                                          'source': 'reviewed: group requires an answer not settled by a verified '
                                                    'fact'},
 ('heldout-26', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-26', 'school'): {'answer': 'University of Oxford',
                            'category': 'expected',
                            'source': 'profile:synthetic-applicant-v2'},
 ('heldout-26', 'she/her'): {'category': 'drafted',
                             'members': {'he/him': 'unselected',
                                         'other/not listed': 'unselected',
                                         'prefer not to answer': 'unselected',
                                         'she/her': 'unselected',
                                         'they/them': 'unselected',
                                         'xe/xem': 'unselected',
                                         'ze/zim': 'unselected'},
                             'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'still student?'): {'category': 'drafted',
                                    'members': {'still student?': 'unselected'},
                                    'source': 'reviewed: required answer is not a verified applicant fact'},
 ('heldout-26', 'they/them'): {'category': 'drafted',
                               'members': {'he/him': 'unselected',
                                           'other/not listed': 'unselected',
                                           'prefer not to answer': 'unselected',
                                           'she/her': 'unselected',
                                           'they/them': 'unselected',
                                           'xe/xem': 'unselected',
                                           'ze/zim': 'unselected'},
                               'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'two or more races (not hispanic or latino)'): {'category': 'drafted',
                                                                'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                            'asian (not hispanic or latino)': 'unselected',
                                                                            'black or african american (not hispanic or latino)': 'unselected',
                                                                            'decline to self-identify': 'unselected',
                                                                            'hispanic or latino': 'unselected',
                                                                            'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                            'two or more races (not hispanic or latino)': 'unselected',
                                                                            'white (not hispanic or latino)': 'unselected'},
                                                                'source': 'reviewed: group requires an answer not '
                                                                          'settled by a verified fact'},
 ('heldout-26', 'what are your compensation expectations?'): {'category': 'drafted',
                                                              'source': 'reviewed: required answer is not a verified '
                                                                        'applicant fact or unique standing essay'},
 ('heldout-26', 'white (not hispanic or latino)'): {'category': 'drafted',
                                                    'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                'asian (not hispanic or latino)': 'unselected',
                                                                'black or african american (not hispanic or latino)': 'unselected',
                                                                'decline to self-identify': 'unselected',
                                                                'hispanic or latino': 'unselected',
                                                                'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                'two or more races (not hispanic or latino)': 'unselected',
                                                                'white (not hispanic or latino)': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-26', 'will you now or in the future require ibotta to commence ("sponsor") an immigration case in order to employ you (for example, h-1b or other employment-based immigration case)? this is sometimes called "sponsorship" for an employment-based visa status.'): {'answer': 'No',
                                                                                                                                                                                                                                                                                 'category': 'expected',
                                                                                                                                                                                                                                                                                 'members': {'no': 'selected',
                                                                                                                                                                                                                                                                                             'yes': 'unselected'},
                                                                                                                                                                                                                                                                                 'source': 'reviewed '
                                                                                                                                                                                                                                                                                           'from '
                                                                                                                                                                                                                                                                                           'captured '
                                                                                                                                                                                                                                                                                           'question/options '
                                                                                                                                                                                                                                                                                           'and '
                                                                                                                                                                                                                                                                                           'synthetic '
                                                                                                                                                                                                                                                                                           'profile'},
 ('heldout-26', 'xe/xem'): {'category': 'drafted',
                            'members': {'he/him': 'unselected',
                                        'other/not listed': 'unselected',
                                        'prefer not to answer': 'unselected',
                                        'she/her': 'unselected',
                                        'they/them': 'unselected',
                                        'xe/xem': 'unselected',
                                        'ze/zim': 'unselected'},
                            'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'yes'): {'category': 'drafted',
                         'members': {'n/a - local to denver': 'unselected', 'no': 'unselected', 'yes': 'unselected'},
                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-26', 'ze/zim'): {'category': 'drafted',
                            'members': {'he/him': 'unselected',
                                        'other/not listed': 'unselected',
                                        'prefer not to answer': 'unselected',
                                        'she/her': 'unselected',
                                        'they/them': 'unselected',
                                        'xe/xem': 'unselected',
                                        'ze/zim': 'unselected'},
                            'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-27', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-27', 'can you work on-site in san francisco during the week?'): {'category': 'drafted',
                                                                            'source': 'reviewed: required answer is '
                                                                                      'not a verified applicant fact '
                                                                                      'or unique standing essay'},
 ('heldout-27', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-27', 'linkedin?'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                               'category': 'expected',
                               'source': 'profile:synthetic-applicant-v2'},
 ('heldout-27', 'name'): {'answer': 'Morgan Example',
                          'category': 'expected',
                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-27', "no, i can't legally work in the us yet"): {'answer': 'Yes',
                                                            'category': 'expected',
                                                            'members': {"no, i can't legally work in the us yet": 'unselected',
                                                                        'yes': 'selected',
                                                                        'yes, but i will need a visa transfer': 'unselected',
                                                                        'yes, but i will need visa sponsorship in the future': 'unselected'},
                                                            'source': 'reviewed from captured question/options and '
                                                                      'synthetic profile'},
 ('heldout-27', 'please link your github profile'): {'answer': 'https://github.com/example-candidate',
                                                     'category': 'expected',
                                                     'source': 'profile:synthetic-applicant-v2'},
 ('heldout-27', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-27', 'tell us about the most recent user-facing feature you personally shipped. use three bullets'): {'category': 'drafted',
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
 ('heldout-27', 'what can we look at?'): {'category': 'drafted',
                                          'source': 'reviewed: required answer is not a verified applicant fact or '
                                                    'unique standing essay'},
 ('heldout-27', 'yes'): {'category': 'drafted',
                         'members': {"no, i can't legally work in the us yet": 'unselected',
                                     'yes': 'unselected',
                                     'yes, but i will need a visa transfer': 'unselected',
                                     'yes, but i will need visa sponsorship in the future': 'unselected'},
                         'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-27', 'yes, but i will need a visa transfer'): {'category': 'drafted',
                                                          'members': {"no, i can't legally work in the us yet": 'unselected',
                                                                      'yes': 'unselected',
                                                                      'yes, but i will need a visa transfer': 'unselected',
                                                                      'yes, but i will need visa sponsorship in the future': 'unselected'},
                                                          'source': 'reviewed: group requires an answer not settled by '
                                                                    'a verified fact'},
 ('heldout-27', 'yes, but i will need visa sponsorship in the future'): {'category': 'drafted',
                                                                         'members': {"no, i can't legally work in the us yet": 'unselected',
                                                                                     'yes': 'unselected',
                                                                                     'yes, but i will need a visa transfer': 'unselected',
                                                                                     'yes, but i will need visa sponsorship in the future': 'unselected'},
                                                                         'source': 'reviewed: group requires an answer '
                                                                                   'not settled by a verified fact'},
 ('heldout-28', ''): {'blank': True, 'category': 'expected', 'source': 'reviewed: optional field remains empty'},
 ('heldout-28', '1-2 years'): {'category': 'drafted',
                               'members': {'1-2 years': 'unselected',
                                           '3-5 years': 'unselected',
                                           '6-8 years': 'unselected',
                                           '8+': 'unselected'},
                               'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', '3-5 years'): {'category': 'drafted',
                               'members': {'1-2 years': 'unselected',
                                           '3-5 years': 'unselected',
                                           '6-8 years': 'unselected',
                                           '8+': 'unselected'},
                               'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', '6-8 years'): {'category': 'drafted',
                               'members': {'1-2 years': 'unselected',
                                           '3-5 years': 'unselected',
                                           '6-8 years': 'unselected',
                                           '8+': 'unselected'},
                               'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', '8+'): {'category': 'drafted',
                        'members': {'1-2 years': 'unselected',
                                    '3-5 years': 'unselected',
                                    '6-8 years': 'unselected',
                                    '8+': 'unselected'},
                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', 'american indian or alaska native (not hispanic or latino)'): {'category': 'drafted',
                                                                               'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                           'asian (not hispanic or latino)': 'unselected',
                                                                                           'black or african american (not hispanic or latino)': 'unselected',
                                                                                           'decline to self-identify': 'unselected',
                                                                                           'hispanic or latino': 'unselected',
                                                                                           'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                           'two or more races (not hispanic or latino)': 'unselected',
                                                                                           'white (not hispanic or latino)': 'unselected'},
                                                                               'source': 'reviewed: group requires an '
                                                                                         'answer not settled by a '
                                                                                         'verified fact'},
 ('heldout-28', 'are you at least 18 years of age?'): {'category': 'drafted',
                                                       'members': {'no': 'unselected', 'yes': 'unselected'},
                                                       'source': 'reviewed: group requires an answer not settled by a '
                                                                 'verified fact'},
 ('heldout-28', 'are you legally authorized to work in the united states?'): {'answer': 'Yes',
                                                                              'category': 'expected',
                                                                              'members': {'no': 'unselected',
                                                                                          'yes': 'selected'},
                                                                              'source': 'reviewed from captured '
                                                                                        'question/options and '
                                                                                        'synthetic profile'},
 ('heldout-28', 'asian (not hispanic or latino)'): {'category': 'drafted',
                                                    'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                'asian (not hispanic or latino)': 'unselected',
                                                                'black or african american (not hispanic or latino)': 'unselected',
                                                                'decline to self-identify': 'unselected',
                                                                'hispanic or latino': 'unselected',
                                                                'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                'two or more races (not hispanic or latino)': 'unselected',
                                                                'white (not hispanic or latino)': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-28', 'black or african american (not hispanic or latino)'): {'category': 'drafted',
                                                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                    'asian (not hispanic or latino)': 'unselected',
                                                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                                                    'decline to self-identify': 'unselected',
                                                                                    'hispanic or latino': 'unselected',
                                                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                                                    'white (not hispanic or latino)': 'unselected'},
                                                                        'source': 'reviewed: group requires an answer '
                                                                                  'not settled by a verified fact'},
 ('heldout-28', 'decline to self-identify'): {'by_label': {'control 31': {'category': 'drafted',
                                                                          'members': {'decline to self-identify': 'unselected',
                                                                                      'female': 'unselected',
                                                                                      'male': 'unselected'},
                                                                          'source': 'reviewed: group requires an '
                                                                                    'answer not settled by a verified '
                                                                                    'fact'},
                                                           'control 32': {'category': 'drafted',
                                                                          'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                      'asian (not hispanic or latino)': 'unselected',
                                                                                      'black or african american (not hispanic or latino)': 'unselected',
                                                                                      'decline to self-identify': 'unselected',
                                                                                      'hispanic or latino': 'unselected',
                                                                                      'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                      'two or more races (not hispanic or latino)': 'unselected',
                                                                                      'white (not hispanic or latino)': 'unselected'},
                                                                          'source': 'reviewed: group requires an '
                                                                                    'answer not settled by a verified '
                                                                                    'fact'}},
                                              'category': 'drafted',
                                              'source': 'reviewed: repeated heading'},
 ('heldout-28', 'email'): {'answer': 'morgan@example.test',
                           'category': 'expected',
                           'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'female'): {'category': 'drafted',
                            'members': {'decline to self-identify': 'unselected',
                                        'female': 'unselected',
                                        'male': 'unselected'},
                            'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', 'full name'): {'answer': 'Morgan Example',
                               'category': 'expected',
                               'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'github profile url'): {'answer': 'https://github.com/example-candidate',
                                        'category': 'expected',
                                        'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'hispanic or latino'): {'category': 'drafted',
                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                    'asian (not hispanic or latino)': 'unselected',
                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                    'decline to self-identify': 'unselected',
                                                    'hispanic or latino': 'unselected',
                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                    'white (not hispanic or latino)': 'unselected'},
                                        'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', 'i am not a protected veteran'): {'category': 'drafted',
                                                  'members': {'i am not a protected veteran': 'unselected',
                                                              'i decline to self-identify for protected veteran status': 'unselected',
                                                              'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                  'source': 'reviewed: group requires an answer not settled by a '
                                                            'verified fact'},
 ('heldout-28', 'i decline to self-identify for protected veteran status'): {'category': 'drafted',
                                                                             'members': {'i am not a protected veteran': 'unselected',
                                                                                         'i decline to self-identify for protected veteran status': 'unselected',
                                                                                         'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                                             'source': 'reviewed: group requires an '
                                                                                       'answer not settled by a '
                                                                                       'verified fact'},
 ('heldout-28', 'i identify as one or more of the classifications of protected veteran listed above'): {'category': 'drafted',
                                                                                                        'members': {'i am not a protected veteran': 'unselected',
                                                                                                                    'i decline to self-identify for protected veteran status': 'unselected',
                                                                                                                    'i identify as one or more of the classifications of protected veteran listed above': 'unselected'},
                                                                                                        'source': 'reviewed: '
                                                                                                                  'group '
                                                                                                                  'requires '
                                                                                                                  'an '
                                                                                                                  'answer '
                                                                                                                  'not '
                                                                                                                  'settled '
                                                                                                                  'by '
                                                                                                                  'a '
                                                                                                                  'verified '
                                                                                                                  'fact'},
 ('heldout-28', 'if not currently in the bay area, are you willing to relocate near our foster city, ca office?'): {'answer': 'Yes',
                                                                                                                    'category': 'expected',
                                                                                                                    'members': {'no': 'unselected',
                                                                                                                                'yes': 'selected'},
                                                                                                                    'source': 'reviewed '
                                                                                                                              'from '
                                                                                                                              'captured '
                                                                                                                              'question/options '
                                                                                                                              'and '
                                                                                                                              'synthetic '
                                                                                                                              'profile'},
 ('heldout-28', 'if open to relocation in order to accommodate, please select "yes".'): {'answer': 'Yes',
                                                                                         'category': 'expected',
                                                                                         'members': {'no': 'unselected',
                                                                                                     'yes': 'selected'},
                                                                                         'source': 'reviewed from '
                                                                                                   'captured '
                                                                                                   'question/options '
                                                                                                   'and synthetic '
                                                                                                   'profile'},
 ('heldout-28', 'if you want to share something you built with replit please share below.'): {'blank': True,
                                                                                              'category': 'expected',
                                                                                              'source': 'reviewed: '
                                                                                                        'optional '
                                                                                                        'field remains '
                                                                                                        'empty'},
 ('heldout-28', 'linkedin profile url'): {'answer': 'https://www.linkedin.com/in/example-candidate/',
                                          'category': 'expected',
                                          'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'location'): {'answer': 'San Francisco, California, United States',
                              'category': 'expected',
                              'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'male'): {'category': 'drafted',
                          'members': {'decline to self-identify': 'unselected',
                                      'female': 'unselected',
                                      'male': 'unselected'},
                          'source': 'reviewed: group requires an answer not settled by a verified fact'},
 ('heldout-28', 'native hawaiian or other pacific islander (not hispanic or latino)'): {'category': 'drafted',
                                                                                        'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                                                    'asian (not hispanic or latino)': 'unselected',
                                                                                                    'black or african american (not hispanic or latino)': 'unselected',
                                                                                                    'decline to self-identify': 'unselected',
                                                                                                    'hispanic or latino': 'unselected',
                                                                                                    'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                                                    'two or more races (not hispanic or latino)': 'unselected',
                                                                                                    'white (not hispanic or latino)': 'unselected'},
                                                                                        'source': 'reviewed: group '
                                                                                                  'requires an answer '
                                                                                                  'not settled by a '
                                                                                                  'verified fact'},
 ('heldout-28', 'phone number'): {'answer': '+14155550139',
                                  'category': 'expected',
                                  'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'portfolio url'): {'answer': 'https://example.test/',
                                   'category': 'expected',
                                   'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'replit profile url'): {'answer': 'https://replit.com/@example-candidate',
                                        'category': 'expected',
                                        'source': 'profile:synthetic-applicant-v2'},
 ('heldout-28', 'resume'): {'answer': 'morgan-example-resume.pdf',
                            'category': 'expected',
                            'source': 'profile:synthetic resume'},
 ('heldout-28', 'two or more races (not hispanic or latino)'): {'category': 'drafted',
                                                                'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                            'asian (not hispanic or latino)': 'unselected',
                                                                            'black or african american (not hispanic or latino)': 'unselected',
                                                                            'decline to self-identify': 'unselected',
                                                                            'hispanic or latino': 'unselected',
                                                                            'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                            'two or more races (not hispanic or latino)': 'unselected',
                                                                            'white (not hispanic or latino)': 'unselected'},
                                                                'source': 'reviewed: group requires an answer not '
                                                                          'settled by a verified fact'},
 ('heldout-28', 'what excites you about replit?'): {'category': 'drafted',
                                                    'source': 'reviewed: required answer is not a verified applicant '
                                                              'fact or unique standing essay'},
 ('heldout-28', 'what is your desired salary range?'): {'category': 'drafted',
                                                        'source': 'reviewed: required answer is not a verified '
                                                                  'applicant fact or unique standing essay'},
 ('heldout-28', 'white (not hispanic or latino)'): {'category': 'drafted',
                                                    'members': {'american indian or alaska native (not hispanic or latino)': 'unselected',
                                                                'asian (not hispanic or latino)': 'unselected',
                                                                'black or african american (not hispanic or latino)': 'unselected',
                                                                'decline to self-identify': 'unselected',
                                                                'hispanic or latino': 'unselected',
                                                                'native hawaiian or other pacific islander (not hispanic or latino)': 'unselected',
                                                                'two or more races (not hispanic or latino)': 'unselected',
                                                                'white (not hispanic or latino)': 'unselected'},
                                                    'source': 'reviewed: group requires an answer not settled by a '
                                                              'verified fact'},
 ('heldout-28', 'will you now, or in the future, require sponsorship for employment visa status (e.g. h-1b visa status)?'): {'answer': 'No',
                                                                                                                             'category': 'expected',
                                                                                                                             'members': {'no': 'selected',
                                                                                                                                         'yes': 'unselected'},
                                                                                                                             'source': 'reviewed '
                                                                                                                                       'from '
                                                                                                                                       'captured '
                                                                                                                                       'question/options '
                                                                                                                                       'and '
                                                                                                                                       'synthetic '
                                                                                                                                       'profile'}}
