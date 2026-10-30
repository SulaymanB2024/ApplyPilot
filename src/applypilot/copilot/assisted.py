# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Assisted-mode fill policy: fill every field the applicant reviews before Submit.

Auto-submit keeps the strict planner unchanged. In assisted mode the applicant
reviews each form and presses Submit himself, so leaving a field blank is the
wrong default. Every proposal carries a tier, so his review can highlight
anything that is not a verified fact:

1. verified: a profile fact, as in strict mode;
2. derived: computed from his own fields (``ProfileV2.derived``), or the referral
   source taken from where the posting was actually found;
3. drafted: an open question answered from his résumé and profile facts only;
4. default: a voluntary EEO question declined, or an optional field left empty;
5. ask once: only he can answer; collected across forms, never guessed.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from datetime import date
from typing import Any, Callable

from applypilot.answers.drafts import build_narrative_draft, is_optional_additional_information
from applypilot.decide.forms.eeo import eeo_category
from applypilot.profile_v2 import ProfileV2
from applypilot.profile_v2.models import EEOPreferenceValue
from applypilot.us_states import US_STATES

VERIFIED, DERIVED, DRAFTED, DEFAULT, ASK = 1, 2, 3, 4, 5

# Where a planner slot's value comes from in the profile, to tell a derived value from a stated one.
_SLOT_PATHS = {
    "contact.phone_country_code": "contact.phone",
    "employment.company": "experience.0.organization",
    "employment.title": "experience.0.title",
    "screening.work_authorization": "work_authorization.countries",
    "screening.sponsorship": "sponsorship.requires_future",
    "education.end_date": "education.0.end_date",
    "education.graduation_date": "education.0.end_date",
}
_NARRATIVE = re.compile(r"^narrative or third-party context|explicit answer", re.I)
_TEXT_CONTROLS = {"text", "textarea"}
_AT_FILL_TIME = re.compile(r"async_options|combobox_requires|location_requires", re.I)
_WORKED_HERE = re.compile(r"\b(?:ever )?(?:worked|been employed) (?:for|at|by)\b", re.I)
_ENROLLED = re.compile(r"\b(?:currently )?enrolled\b.*\b(?:university|college|degree|program)\b", re.I)
_OTHER_URL = re.compile(r"^(?:other|additional) (?:url|link|website)\b", re.I)
_LOCATION_CHOICE = re.compile(r"\bwhich (?:office|location)\b.*\bapplying\b|\blocation (?:are you )?applying for\b", re.I)
_HEARD = re.compile(r"\bhow did you (?:hear|learn|find out) about\b", re.I)
_GRADUATION = re.compile(r"\b(?:expected )?graduation (?:date|term|semester)\b|\bwhen (?:do|will) you graduate\b", re.I)
_DISCIPLINE = re.compile(r"^(?:discipline|major|field of study|area of study)\b", re.I)
_DEGREE_FIELD = re.compile(r"^(?:bachelor|master|doctor|associate)(?:'?s)? of (?:(?:science|arts) in )?(.+)$", re.I)
_GENERIC_FIELDS = {"science", "arts", "applied science", "fine arts", "philosophy", "liberal arts"}
# Availability only: a bare "Start date month/year" is usually an education or employment entry.
_START = re.compile(r"\bearliest (?:start|available|possible)\b|\bwhen (?:can|could|would) you (?:start|begin)\b"
                    r"|\bavailable to (?:start|begin)\b|\b(?:desired|preferred|anticipated|earliest) start\b"
                    r"|\bstart(?:ing)? date\b.*\b(?:role|position|internship|job|with us|program)\b", re.I)
_RESIDE_STATE = re.compile(r"^(?:in )?(?:which|what)\b(?!.*\bcity\b).*\bstate\b.*\b(?:reside|live|be based|be located)\b"
                          r"|^(?:your )?state of residence\b", re.I)
_AVAILABLE_CITIES = re.compile(r"^(?:in )?(?:which|what) (?:cities|city|locations?|offices?)\b.*\b(?:available|willing|able|open) to work\b",
                               re.I)
_LANGUAGES = re.compile(r"\blanguages?\b.*\b(?:speak|fluent(?:ly)?|proficien\w*)\b|\blanguage skills?\b", re.I)
_MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
           "November", "December")


def _job_state(location: str | None) -> str | None:
    """The one US state a posting's location names ("New York, NY" -> "new york"); None when remote or unclear."""
    if not location or re.search(r"\bremote\b", location, re.I):
        return None
    found = {name for name in US_STATES if re.search(rf"\b{re.escape(name)}\b", location, re.I)}
    found |= {name for name, code in US_STATES.items() if re.search(rf",\s*{code}\b", location, re.I)}
    return found.pop() if len(found) == 1 else None


def _choice(options: tuple[str, ...], wanted: str) -> str | None:
    """The single offered option that is exactly ``wanted``; any value when options load on open."""
    if not options:
        return wanted
    matches = [option for option in options if option.strip().casefold() == wanted.casefold()]
    return matches[0] if len(matches) == 1 else None


@dataclass
class AssistedPolicy:
    """Fill-everything policy for forms the applicant reviews before Submit."""

    resume_text: str = ""
    # Where the posting was found; the truthful answer to "how did you hear about us".
    discovery_source: str = "Company website"
    use_configured_llm: bool = True
    draft: Callable[..., Any] = build_narrative_draft
    asked: dict[str, str] = field(default_factory=dict)  # normalized question -> as asked, across forms
    _defaulted_eeo: set[str] = field(default_factory=set)
    _derived_here: set[str] = field(default_factory=set)

    def profile(self, profile: ProfileV2) -> ProfileV2:
        """The profile with assisted defaults: EEO declined and the referral source, in memory only."""
        eeo = profile.eeo
        updates = {}
        for category in ("gender", "race_ethnicity", "veteran_status", "disability_status"):
            preference = getattr(eeo, category)
            if preference.preference == EEOPreferenceValue.NEEDS_REVIEW and not preference.answer:
                updates[category] = preference.model_copy(update={"preference": EEOPreferenceValue.DECLINE})
                self._defaulted_eeo.add(category)
        if updates:
            profile = profile.model_copy(update={"eeo": eeo.model_copy(update=updates)})
        if not profile.screening.referral_source and self.discovery_source:
            profile = profile.model_copy(update={"screening": profile.screening.model_copy(
                update={"referral_source": self.discovery_source})})
            self._derived_here.add("screening.referral_source")
        return profile

    def _derive(self, question: str, proposal: Any, profile: ProfileV2, job: Any) -> Any:
        """Tier-2 answers from his own data or the posting (review, Oct 29)."""
        if _WORKED_HERE.search(question) and job.employer and job.employer.casefold() in question.casefold():
            worked = job.employer.casefold() in self.resume_text.casefold() or any(
                job.employer.casefold() in item.organization.casefold() for item in profile.experience)
            return None if worked else _choice(proposal.options, "No")
        if _ENROLLED.search(question) and not _GRADUATION.search(question) and profile.education:
            education = profile.education[0]
            enrolled = education.current if education.current is not None else (
                education.end_date >= date.today() if education.end_date else None)
            return None if enrolled is None else _choice(proposal.options, "Yes" if enrolled else "No")
        if _OTHER_URL.search(question):
            return next((str(link.url) for link in profile.links if link.label in {"portfolio", "website"}), None)
        if _LOCATION_CHOICE.search(question) and job.location and proposal.options:
            return _choice(proposal.options, job.location)
        if _HEARD.search(question) and proposal.options and self.discovery_source.casefold() == "company website":
            # Found on the employer's own job board: its one "<Employer> Career Site" style option.
            site = re.compile(rf"^(?:company|{re.escape(job.employer or 'company')})\b.*\b(?:career|careers|jobs|website|site)\b"
                              r"|^company website$", re.I)
            offered = [option for option in proposal.options if site.search(option.strip())]
            return offered[0] if len(offered) == 1 else None
        if _GRADUATION.search(question) and proposal.options and profile.education:
            # His graduation date as the term a form offers ("Spring 2027").
            education = profile.education[0]
            enrolled = education.current if education.current is not None else (
                education.end_date >= date.today() if education.end_date else None)
            if enrolled and education.end_date:
                month = education.end_date.month
                term = "Spring" if month <= 5 else "Summer" if month <= 8 else "Fall"
                return _choice(proposal.options, f"{term} {education.end_date.year}")
        if _DISCIPLINE.search(question) and proposal.options and profile.education:
            # The field named in his degree ("Bachelor of Business Administration").
            named = _DEGREE_FIELD.match((profile.education[0].degree or "").strip())
            field_name = named.group(1).strip() if named else ""
            if field_name and field_name.casefold() not in _GENERIC_FIELDS:
                return _choice(proposal.options, field_name)
        if _START.search(question) and profile.start_date.earliest:
            # The part of his earliest start date the question asks for ("2027", "June", "Summer 2027").
            start = profile.start_date.earliest
            month = _MONTHS[start.month - 1]
            if re.search(r"\byear\b", question, re.I):
                return _choice(proposal.options, str(start.year))
            if re.search(r"\bmonth\b", question, re.I):
                return _choice(proposal.options, month)
            if proposal.options:
                season = "Spring" if start.month <= 5 else "Summer" if start.month <= 8 else "Fall"
                for wanted in (f"{month} {start.year}", f"{season} {start.year}"):
                    if (offered := _choice(proposal.options, wanted)) is not None:
                        return offered
                return None
            return f"{month} {start.day}, {start.year}"
        if _RESIDE_STATE.search(question) and profile.contact.region:
            # Where he will live: the posting's US state for an on-site role (he will relocate), else his own.
            state = _job_state(job.location) if profile.relocation.willing else None
            name = state or profile.contact.region
            if proposal.options:
                code = US_STATES.get(name.casefold(), "")
                for wanted in (name, code.upper()):
                    if wanted and (offered := _choice(proposal.options, wanted)) is not None:
                        return offered
                return None
            return name.title() if name.islower() else name
        if _AVAILABLE_CITIES.search(question) and job.location and profile.relocation.willing:
            # The city the posting itself is in: the offered option naming it, or its name when the
            # options load only once the list is opened.
            if not proposal.options:
                city = job.location.split(";")[0].split(",")[0].strip()
                return None if not city or re.search(r"\bremote\b", city, re.I) else city
            offered = [option for option in proposal.options
                       if option.strip() and option.strip().casefold() in job.location.casefold()]
            return offered[0] if len(offered) == 1 else None
        if _LANGUAGES.search(question) and profile.screening.languages:
            # The languages he lists; a list that loads on open gets the first, matched when it opens.
            return _choice(proposal.options, profile.screening.languages[0])
        return None

    def _facts(self) -> list[tuple[str, str]]:
        lines = [" ".join(line.split()) for line in self.resume_text.splitlines()]
        return [(f"resume.{index}", line) for index, line in enumerate(lines) if len(line) > 2][:120]

    def upgrade(self, plan: Any, profile: ProfileV2) -> Any:
        """Tier every proposal; draft open questions; collect what only he can answer."""
        job = plan.job
        tiers: dict[str, int] = {}
        fields = []
        for proposal in plan.fields:
            path = _SLOT_PATHS.get(proposal.slot, proposal.slot)
            if proposal.state == "ready":
                category = eeo_category(proposal.label or "")
                if category in self._defaulted_eeo:
                    tier = DEFAULT
                elif path in profile.derived or path in self._derived_here:
                    tier = DERIVED
                else:
                    tier = VERIFIED
                fields.append(replace(proposal, tier=tier))
                if proposal.group_id:
                    tiers[proposal.group_id] = tier
                continue
            if proposal.state == "skipped":
                fields.append(proposal)  # tiered with its group below
                continue
            question = (proposal.label or "").strip()
            derived = self._derive(question, proposal, profile, job)
            if derived is not None:
                fields.append(replace(proposal, state="ready", value=derived, tier=DERIVED,
                                      reason="assisted: derived from your profile, résumé or the posting"))
                continue
            if proposal.control_type in _TEXT_CONTROLS and not (proposal.reason or "").startswith("conditional follow-up") and (
                    _NARRATIVE.search(proposal.reason or "") or proposal.control_type == "textarea"):
                optional_info = is_optional_additional_information(question, required=proposal.required)
                link = next((str(link.url) for link in profile.links if link.label in {"portfolio", "website"}), None)
                if optional_info and (profile.standing.additional_information or link):
                    value = profile.standing.additional_information or f"Portfolio: {link}"
                else:
                    value = self.draft(question=question, field_id=proposal.field_id,
                                       job_context_key=proposal.answer_context_key, profile=profile,
                                       employer=job.employer, title=job.title, description=job.description,
                                       use_configured_llm=self.use_configured_llm,
                                       extra_facts=self._facts()).value
                if value:
                    fields.append(replace(proposal, state="ready", value=value, tier=DRAFTED,
                                          reason="assisted: drafted from your résumé and profile"))
                    continue
            if proposal.slot not in ("", "unknown") and _AT_FILL_TIME.search(proposal.reason or ""):
                fields.append(proposal)  # a known fact whose options load when opened: the run fills it
                continue
            if not proposal.required and not proposal.group_required:
                fields.append(replace(proposal, tier=DEFAULT, reason=proposal.reason or "optional, left empty"))
                continue
            key = " ".join(question.casefold().split())
            self.asked.setdefault(key, question)
            fields.append(replace(proposal, tier=ASK))
        fields = [replace(item, tier=tiers.get(item.group_id, DEFAULT)) if item.state == "skipped" and not item.tier
                  else item for item in fields]
        return replace(plan, fields=tuple(fields))




def assisted_metric(plan_fields: list[dict[str, Any]]) -> dict[str, Any]:
    """(tier 1-4 filled) / all fields, and the tier-5 count."""
    total = len(plan_fields)
    counts = {tier: sum(int(item.get("tier") or 0) == tier for item in plan_fields) for tier in range(1, 6)}
    filled = sum(counts[tier] for tier in (VERIFIED, DERIVED, DRAFTED, DEFAULT))
    return {"fields": total, "filled_tiers_1_4": filled, "ask_once": counts[ASK], "by_tier": counts,
            "assisted_percent": round(100 * filled / total, 1) if total else None}
