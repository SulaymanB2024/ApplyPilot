# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Values derived from a legacy profile's own fields, and recorded as derived."""
from __future__ import annotations

from datetime import date

from applypilot.profile_v2.migration import migrate_legacy_profile

LEGACY = {
    "personal": {"full_name": "Morgan Example", "phone": "415-555-0139", "country": "United States"},
    "work_authorization": {"legally_authorized_to_work": True, "require_sponsorship": False},
    "experience": {"current_company": "Example Labs", "current_title": "Analyst"},
    "education": {"school": "Example University", "primary_degree": "Bachelor of Science",
                  "expected_graduation_date": "May 2027", "cumulative_gpa": "3.7", "gpa_scale": "4.0",
                  "current_student": True},
}


def test_a_legacy_profile_derives_only_from_its_own_fields_and_says_so() -> None:
    profile = migrate_legacy_profile(LEGACY)
    assert (profile.contact.first_name, profile.contact.last_name) == ("Morgan", "Example")
    assert profile.contact.phone == "+14155550139"
    assert profile.work_authorization.countries == ["United States"]
    assert (profile.sponsorship.requires_now, profile.sponsorship.requires_future) == (False, False)
    assert [(item.organization, item.title, item.current) for item in profile.experience] == [
        ("Example Labs", "Analyst", True)]
    education = profile.education[0]
    assert (education.end_date, education.gpa, education.current) == (date(2027, 5, 1), "3.7/4.0", True)
    assert set(profile.derived) == {"contact.first_name", "contact.last_name", "contact.phone",
                                    "work_authorization.countries", "sponsorship.requires_future",
                                    "experience.0.organization", "experience.0.title", "education.0.end_date"}


def test_nothing_is_derived_when_the_fields_do_not_support_it() -> None:
    profile = migrate_legacy_profile({"personal": {"full_name": "Mary Ann Example", "phone": "+44 20 7946 0000",
                                                   "country": "United Kingdom"},
                                      "work_authorization": {}, "education": {"school": "Example University",
                                                                              "expected_graduation_date": "soon"}})
    assert (profile.contact.first_name, profile.contact.last_name) == (None, None)  # three words: not split
    assert profile.contact.phone == "+44 20 7946 0000"
    assert profile.work_authorization.countries == [] and profile.sponsorship.requires_future is None
    assert profile.experience == [] and profile.education[0].end_date is None
    assert profile.derived == []


def test_a_stated_age_answer_is_carried_over_as_a_fact() -> None:
    assert migrate_legacy_profile({"eligibility": {"is_at_least_18": True}}).screening.at_least_18 is True
    assert migrate_legacy_profile({}).screening.at_least_18 is None

