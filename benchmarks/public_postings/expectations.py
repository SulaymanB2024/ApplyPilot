# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Manually reviewed allowable values for this public development sample.

This whitelist is independent of ApplyPilot's rules/model. Anything absent has
no explicit answer in the synthetic profile, or needs a job-specific choice,
document, consent, or narrative. Withheld fields never count as correctly filled.
"""
import re


def key(value):
    return re.sub(r'\s+', ' ', value).strip(' *✱:').casefold()


VALUES = {
    'first name': ['Morgan'], 'last name': ['Example'],
    'name': ['Morgan Example'], 'full name': ['Morgan Example'], 'legal name': ['Morgan Example'],
    'preferred first name': ['Mo'], 'preferred name | what would you like us to call you?': ['Mo'],
    'email': ['morgan@example.test'], 'confirm your email': ['morgan@example.test'],
    'phone': ['+14155550139'], 'phone number': ['+14155550139'],
    'location (city)': ['San Francisco'], 'city': ['San Francisco'],
    'current location': ['San Francisco, California, United States'],
    'what country are you based in?': ['United States'],
    'please select the country where you currently reside.': ['United States'],
    'if located in the us, in what city and state do you reside?': ['San Francisco, California'],
    'current company': ['Example Labs'],
    'who is your current or most recent employer?': ['Example Labs'],
    'who is your current or previous employer?': ['Example Labs'],
    'what is your current or most recent job title?': ['Engineer'],
    'what is your current or previous job title?': ['Engineer'],
    'linkedin': ['https://www.linkedin.com/in/example-candidate/'],
    'linkedin profile': ['https://www.linkedin.com/in/example-candidate/'],
    'linkedin url': ['https://www.linkedin.com/in/example-candidate/'],
    'would you like to include your linkedin profile, personal website or blog?': ['https://www.linkedin.com/in/example-candidate/','https://example.test/'],
    'github url': ['https://github.com/example-candidate'],
    'github': ['example-candidate'],  # Linear explicitly asks for a username.
    'website': ['https://example.test/'], 'other website': ['https://example.test/'],
    'portfolio url': ['https://example.test/'],
    'facebook': ['https://www.facebook.com/examplecandidate/'],
    'x': ['https://x.com/examplecandidate'], 'x (fka twitter)': ['https://x.com/examplecandidate'],
    'school': ['University of Oxford'], 'degree': ['Bachelor of Science'],
    'which university are you currently attending or did you last attend? please select "other (school not listed)" if your school is not listed.': ['University of Oxford'],
    'when can you start a new role?': ['2027-06-01'], 'notice period': ['14 days'],
    'where can we find samples of your code?': ['https://github.com/example-candidate'],
    'where can we learn more about you?': ['https://example.test/'],
    'if you have a portfolio, github, or other project showcases, please share a link below.': ['https://github.com/example-candidate','https://example.test/'],
}
SPONSORSHIP = {
    'do you now or will you in the future require immigration sponsorship to work at cloudflare?',
    'will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?',
    'will you now or in the future require sponsorship for employment visa status?',
    'will you now or in the future require sponsorship for employment visa status in the united states?',
}
AUTHORIZATION = {
    'are you authorized to work lawfully in the us?',
    'are you authorized to work in the country you currently reside in?',
}


def allowed(field):
    """Return exact allowable fill values, or [] for an unapproved field."""
    if field.control_type == 'file':
        return []
    question = field.section_heading or field.label
    normalized = key(question)
    if field.control_id == 'country' and field.control_type == 'custom-dropdown':
        return []  # Greenhouse telephone dialing country, not residence.
    if normalized in SPONSORSHIP:
        if field.control_type == 'radio':
            return [True] if key(field.label) == 'no' else []
        return ['No']
    if normalized in AUTHORIZATION:
        # This synthetic applicant explicitly supplied US residence and US rights.
        if field.control_type == 'radio':
            return [True] if key(field.label) == 'yes' else []
        return ['Yes']
    if field.control_type in {'radio','checkbox'}:
        return []  # A 'Phone' group title is not an answer to an SMS consent.
    values = VALUES.get(normalized, [])
    if field.options and field.control_type not in {'radio','checkbox'}:
        return [v for v in values if v in field.options]
    return values
