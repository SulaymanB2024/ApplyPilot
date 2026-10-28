# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Migration from the legacy ``profile.example.json``-shaped profile."""

from __future__ import annotations

from datetime import date
from typing import Any

from .models import (
    Contact,
    EEOPreference,
    EEOPreferences,
    EEOPreferenceValue,
    Education,
    Link,
    ProfileV2,
    Relocation,
    SalaryRules,
    Skill,
    Sponsorship,
    StartDate,
    WorkAuthorization,
)


def migrate_legacy_profile(legacy: dict[str, Any]) -> ProfileV2:
    """Map known legacy fields without inventing missing applicant facts."""

    personal = _mapping(legacy.get("personal"))
    authorization = _mapping(legacy.get("work_authorization"))
    availability = _mapping(legacy.get("availability"))
    compensation = _mapping(legacy.get("compensation"))
    old_education = _mapping(legacy.get("education"))
    skills_boundary = _mapping(legacy.get("skills_boundary"))
    links = [
        Link(label=label, url=value)
        for label, key in (
            ("linkedin", "linkedin_url"),
            ("github", "github_url"),
            ("portfolio", "portfolio_url"),
            ("website", "website_url"),
        )
        if (value := _present(personal.get(key)))
    ]
    education: list[Education] = []
    if school := _present(old_education.get("school")):
        education.append(Education(institution=school, degree=_present(old_education.get("primary_degree"))))
    skill_names: list[str] = []
    for values in skills_boundary.values():
        if isinstance(values, list):
            skill_names.extend(str(value) for value in values if _present(value))
    review = [
        path
        for path, value in (
            ("work_authorization.authorized", authorization.get("legally_authorized_to_work")),
            ("sponsorship.requires_now", authorization.get("require_sponsorship")),
            ("relocation.willing", availability.get("willing_to_relocate")),
        )
        if value is None
    ]
    return ProfileV2(
        contact=Contact(
            full_name=_present(personal.get("full_name")),
            first_name=_present(personal.get("first_name")),
            last_name=_present(personal.get("last_name")),
            preferred_name=_present(personal.get("preferred_name")),
            email=_present(personal.get("email")),
            phone=_present(personal.get("phone")),
            address_line=_present(personal.get("address")),
            city=_present(personal.get("city")),
            region=_present(personal.get("province_state")),
            postal_code=_present(personal.get("postal_code")),
            country=_present(personal.get("country")),
        ),
        links=links,
        education=education,
        skills=[Skill(name=name) for name in dict.fromkeys(skill_names)],
        work_authorization=WorkAuthorization(
            authorized=_optional_bool(authorization.get("legally_authorized_to_work")),
            authorization_type=_present(authorization.get("work_permit_type")),
        ),
        sponsorship=Sponsorship(requires_now=_optional_bool(authorization.get("require_sponsorship"))),
        relocation=Relocation(
            willing=_optional_bool(availability.get("willing_to_relocate")),
            destinations=list(availability.get("preferred_locations") or []),
        ),
        start_date=StartDate(earliest=_optional_date(availability.get("earliest_start_date"))),
        salary=SalaryRules(
            currency=_present(compensation.get("salary_currency")),
            minimum_annual=_optional_int(compensation.get("salary_range_min")),
            maximum_annual=_optional_int(compensation.get("salary_range_max")),
            minimum_hourly=_optional_int(compensation.get("hourly_rate_min")),
        ),
        eeo=_migrate_eeo(_mapping(legacy.get("eeo_voluntary"))),
        review_required=review,
    )


def _migrate_eeo(values: dict[str, Any]) -> EEOPreferences:
    def item(key: str) -> EEOPreference:
        value = _present(values.get(key))
        if value is None:
            return EEOPreference()
        if "decline" in value.lower() or "do not wish to answer" in value.lower() or "prefer not to" in value.lower():
            return EEOPreference(preference=EEOPreferenceValue.DECLINE)
        return EEOPreference(preference=EEOPreferenceValue.APPLICANT_PROVIDED, answer=value)

    return EEOPreferences(
        gender=item("gender"),
        race_ethnicity=item("race_ethnicity"),
        veteran_status=item("veteran_status"),
        disability_status=item("disability_status"),
    )


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _present(value: Any) -> str | None:
    return str(value).strip() if value is not None and str(value).strip() else None


def _optional_bool(value: Any) -> bool | None:
    return value if isinstance(value, bool) else None


def _optional_int(value: Any) -> int | None:
    try:
        return int(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _optional_date(value: Any) -> date | None:
    try:
        return date.fromisoformat(value) if value else None
    except (TypeError, ValueError):
        return None
