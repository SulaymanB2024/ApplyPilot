# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Typed, review-oriented applicant profile models.

Unknown applicant-owned or sensitive facts are represented by ``None``.  Callers
must not turn those values into answers without applicant review.
"""

from __future__ import annotations

from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ProfileModel(BaseModel):
    """Strict base model shared by the version-two profile schema."""

    model_config = ConfigDict(extra="forbid")


class Contact(ProfileModel):
    """Applicant contact details."""

    full_name: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    preferred_name: str | None = None
    email: str | None = None
    phone: str | None = None
    address_line: str | None = None
    city: str | None = None
    region: str | None = None
    postal_code: str | None = None
    country: str | None = None
    # Answers some forms require; empty means ask the applicant.
    pronouns: str | None = None
    name_pronunciation: str | None = None


class Link(ProfileModel):
    """A public professional link owned by the applicant."""

    label: str
    url: HttpUrl


class Education(ProfileModel):
    """One education record."""

    institution: str
    degree: str | None = None
    field_of_study: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    current: bool | None = None
    details: list[str] = Field(default_factory=list)
    # As the applicant states it, for example "3.7/4.0"; never estimated.
    gpa: str | None = None


class BulletVariant(ProfileModel):
    """An evidence-preserving alternative wording of an experience bullet."""

    text: str
    label: str = "source"
    evidence_ids: list[str] = Field(default_factory=list)


class ExperienceBullet(ProfileModel):
    """A source bullet and explicitly stored variants; none are generated implicitly."""

    source: str
    variants: list[BulletVariant] = Field(default_factory=list)


class Experience(ProfileModel):
    """One work or volunteer experience record."""

    organization: str
    title: str
    location: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    current: bool | None = None
    bullets: list[ExperienceBullet] = Field(default_factory=list)


class SkillEvidence(ProfileModel):
    """A pointer to applicant-reviewed evidence for a skill."""

    evidence_id: str
    description: str


class Skill(ProfileModel):
    """A claimed skill and its supporting evidence."""

    name: str
    evidence: list[SkillEvidence] = Field(default_factory=list)


class WorkAuthorization(ProfileModel):
    """Applicant-confirmed work authorization; ``None`` always means needs review."""

    authorized: bool | None = None
    countries: list[str] = Field(default_factory=list)
    authorization_type: str | None = None


class Sponsorship(ProfileModel):
    """Applicant-confirmed present or future sponsorship needs."""

    requires_now: bool | None = None
    requires_future: bool | None = None
    details: str | None = None


class Relocation(ProfileModel):
    """Applicant relocation preferences."""

    willing: bool | None = None
    destinations: list[str] = Field(default_factory=list)
    remote_preference: str | None = None


class StartDate(ProfileModel):
    """Applicant availability."""

    earliest: date | None = None
    notice_period_days: int | None = Field(default=None, ge=0)
    notes: str | None = None


class EEOPreferenceValue(StrEnum):
    """Permitted handling of a voluntary EEO question."""

    NEEDS_REVIEW = "needs_review"
    DECLINE = "decline_to_answer"
    APPLICANT_PROVIDED = "applicant_provided"


class EEOPreference(ProfileModel):
    """Review state for a voluntary EEO answer, never a demographic inference."""

    preference: EEOPreferenceValue = EEOPreferenceValue.NEEDS_REVIEW
    answer: str | None = None


class EEOPreferences(ProfileModel):
    """Voluntary EEO answer preferences."""

    gender: EEOPreference = Field(default_factory=EEOPreference)
    race_ethnicity: EEOPreference = Field(default_factory=EEOPreference)
    veteran_status: EEOPreference = Field(default_factory=EEOPreference)
    disability_status: EEOPreference = Field(default_factory=EEOPreference)


class ScreeningFacts(ProfileModel):
    """Applicant-confirmed answers to recurring screening questions.

    Empty lists and ``None`` mean the applicant has not answered; callers must
    send those questions for review rather than infer an answer.
    """

    languages: list[str] = Field(default_factory=list)
    referral_source: str | None = None
    citizenships: list[str] = Field(default_factory=list)
    permanent_residencies: list[str] = Field(default_factory=list)
    holds_security_clearance: bool | None = None
    eligible_for_security_clearance: bool | None = None
    max_in_office_days_per_week: int | None = Field(default=None, ge=0, le=7)
    timezone: str | None = None
    years_relevant_experience: float | None = Field(default=None, ge=0)
    # Every organization the applicant has worked for, including as an intern,
    # contractor or consultant; "worked for X before?" is answered from it.
    previous_employers: list[str] = Field(default_factory=list)
    bound_by_restrictive_agreement: bool | None = None
    preferred_programming_language: str | None = None
    prior_internships: int | None = Field(default=None, ge=0)
    at_least_18: bool | None = None
    may_contact_current_employer: bool | None = None
    # "internship", "full-time" or "either".
    employment_type: str | None = None
    # A standard 40-hour, Monday-Friday week for a program's full length.
    full_program_availability: bool | None = None
    # The level currently enrolled in; a degree name or generic student status
    # does not establish this fact.
    current_education_level: Literal["undergraduate", "masters", "doctoral", "secondary", "other"] | None = None
    latest_end_date: date | None = None


class StandingConsents(ProfileModel):
    """Decisions the applicant makes once for recurring consent questions.

    ``None`` means ask per job (the question is held for exact-job approval).
    """

    attestation: bool | None = None
    privacy_acknowledgement: bool | None = None
    arbitration: bool | None = None
    recording_consent: bool | None = None
    marketing_opt_in: bool | None = None
    # Typing your full name to agree to an employer's terms. Separate from
    # ``attestation``: an "I agree" acceptance does not extend to a signature.
    typed_signature: bool | None = None


class EssayTemplate(ProfileModel):
    """An applicant-approved answer for a recurring essay question.

    ``match`` holds case-insensitive regular expressions; a question uses the
    template only when exactly one template matches. ``{company}`` and
    ``{role}`` are replaced with the posting's employer and title.
    """

    name: str
    match: list[str]
    template: str


class CopyRules(ProfileModel):
    """Rules for every piece of application copy (essays, notes, letters).

    Text containing a forbidden term (case-insensitive) is never used, and
    experiences at those organizations are left out of drafts. Organizations in
    ``lead_with`` come first in drafts.
    """

    forbidden_terms: list[str] = Field(default_factory=list)
    lead_with: list[str] = Field(default_factory=list)


class StandingAnswers(ProfileModel):
    """Answers the applicant gives once so unattended runs can fill them."""

    consents: StandingConsents = Field(default_factory=StandingConsents)
    copy_rules: CopyRules = Field(default_factory=CopyRules)
    essay_templates: list[EssayTemplate] = Field(default_factory=list)
    additional_information: str | None = None
    employer_prior_employment: Literal["No"] | None = None
    employer_family_affiliation: Literal["No"] | None = None
    employer_international_rotation: Literal["Yes"] | None = None


class SalaryRules(ProfileModel):
    """Applicant-owned compensation constraints, not an authorization to negotiate."""

    currency: str | None = None
    minimum_annual: int | None = Field(default=None, ge=0)
    maximum_annual: int | None = Field(default=None, ge=0)
    minimum_hourly: int | None = Field(default=None, ge=0)
    disclosure: str = "needs_review"
    expectation: str | None = None


class ProfileV2(ProfileModel):
    """Versioned, typed applicant profile."""

    schema_version: Literal["2.0"] = "2.0"
    contact: Contact = Field(default_factory=Contact)
    links: list[Link] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    skills: list[Skill] = Field(default_factory=list)
    work_authorization: WorkAuthorization = Field(default_factory=WorkAuthorization)
    sponsorship: Sponsorship = Field(default_factory=Sponsorship)
    relocation: Relocation = Field(default_factory=Relocation)
    start_date: StartDate = Field(default_factory=StartDate)
    eeo: EEOPreferences = Field(default_factory=EEOPreferences)
    screening: ScreeningFacts = Field(default_factory=ScreeningFacts)
    standing: StandingAnswers = Field(default_factory=StandingAnswers)
    salary: SalaryRules = Field(default_factory=SalaryRules)
    review_required: list[str] = Field(default_factory=list)
    # Paths whose value was computed from the applicant's own fields (a two-word name
    # split, a phone put into international form), not stated directly. Assisted mode
    # shows them as derived so the applicant checks them before Submit.
    derived: list[str] = Field(default_factory=list)
