# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Migration from the legacy ``profile.example.json``-shaped profile."""

from __future__ import annotations

import re
from datetime import date
from typing import Any

from .models import (
    Contact,
    EEOPreference,
    EEOPreferences,
    EEOPreferenceValue,
    Education,
    Experience,
    Link,
    ProfileV2,
    Relocation,
    SalaryRules,
    ScreeningFacts,
    Skill,
    Sponsorship,
    StandingAnswers,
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
    derived: list[str] = []
    education: list[Education] = []
    if school := _present(old_education.get("school")):
        graduation = _month_year(old_education.get("expected_graduation_date"))
        gpa, scale = _present(old_education.get("cumulative_gpa")), _present(old_education.get("gpa_scale"))
        education.append(Education(institution=school, degree=_present(old_education.get("primary_degree")),
                                   end_date=graduation, current=_optional_bool(old_education.get("current_student")),
                                   gpa=f"{gpa}/{scale}" if gpa and scale else gpa))
        if graduation:
            derived.append("education.0.end_date")
    full_name = _present(personal.get("full_name"))
    first, last = _present(personal.get("first_name")), _present(personal.get("last_name"))
    if full_name and not (first or last) and len(full_name.split()) == 2:
        first, last = full_name.split()
        derived += ["contact.first_name", "contact.last_name"]
    country = _present(personal.get("country"))
    phone = _present(personal.get("phone"))
    international = _nanp_phone(phone, country)
    if international and international != phone:
        phone = international
        derived.append("contact.phone")
    authorized = _optional_bool(authorization.get("legally_authorized_to_work"))
    countries = [country] if authorized is not None and country else []
    if countries:
        derived.append("work_authorization.countries")
    sponsored = _optional_bool(authorization.get("require_sponsorship"))
    if sponsored is not None:
        derived.append("sponsorship.requires_future")
    old_experience = _mapping(legacy.get("experience"))
    experience = []
    if (company := _present(old_experience.get("current_company"))) and (title := _present(old_experience.get("current_title"))):
        experience.append(Experience(organization=company, title=title, current=True))
        derived += ["experience.0.organization", "experience.0.title"]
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
            first_name=first,
            last_name=last,
            preferred_name=_present(personal.get("preferred_name")),
            email=_present(personal.get("email")),
            phone=phone,
            address_line=_present(personal.get("address")),
            city=_present(personal.get("city")),
            region=_present(personal.get("province_state")),
            postal_code=_present(personal.get("postal_code")),
            country=country,
        ),
        experience=experience,
        links=links,
        education=education,
        skills=[Skill(name=name) for name in dict.fromkeys(skill_names)],
        work_authorization=WorkAuthorization(
            authorized=authorized, countries=countries,
            authorization_type=_present(authorization.get("work_permit_type")),
        ),
        # One legacy answer, "require sponsorship", covers now and the future.
        sponsorship=Sponsorship(requires_now=sponsored, requires_future=sponsored),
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
        screening=ScreeningFacts(
            at_least_18=_optional_bool(_mapping(legacy.get("eligibility")).get("is_at_least_18")),
            # Preserve only explicitly structured facts; free-text degree names
            # and class years cannot establish current enrollment or availability.
            current_education_level=_mapping(legacy.get("screening")).get("current_education_level"),
            latest_end_date=_optional_date(_mapping(legacy.get("screening")).get("latest_end_date")),
        ),
        standing=StandingAnswers.model_validate(_mapping(legacy.get("standing"))),
        review_required=review,
        derived=derived,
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


_MONTHS = {name: index for index, name in enumerate(
    ("january", "february", "march", "april", "may", "june", "july", "august", "september", "october",
     "november", "december"), start=1)}
_NANP = {"us", "usa", "united states", "united states of america", "canada", "ca"}


def _month_year(value: Any) -> date | None:
    """"May 2027" or "2027-05" as the first of that month; anything else stays missing."""
    text = str(value or "").strip()
    match = re.fullmatch(r"([A-Za-z]+)\.?\s+(\d{4})", text)
    if match and match.group(1).casefold()[:3] in {name[:3] for name in _MONTHS}:
        month = next(index for name, index in _MONTHS.items() if name.startswith(match.group(1).casefold()[:3]))
        return date(int(match.group(2)), month, 1)
    match = re.fullmatch(r"(\d{4})-(\d{2})(?:-\d{2})?", text)
    return date(int(match.group(1)), int(match.group(2)), 1) if match and 1 <= int(match.group(2)) <= 12 else None


def _nanp_phone(phone: str | None, country: str | None) -> str | None:
    """A ten-digit number in a +1 country, in international form; anything else unchanged."""
    if not phone or phone.startswith("+") or (country or "").strip().casefold() not in _NANP:
        return phone
    digits = re.sub(r"\D", "", phone)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return "+1" + digits if len(digits) == 10 else phone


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
