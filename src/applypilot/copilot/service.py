# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local form planning shared by visible-browser handoffs and offline replays."""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import asdict, dataclass, replace
from dataclasses import field as dataclass_field
from datetime import date
from pathlib import Path
from typing import Any, Callable, Collection, Iterable, Mapping
from urllib.parse import urlsplit

from applypilot.answers import AnswerBank, AnswerService
from applypilot.answers.ai_batch import UnresolvedQuestion, suggest_answers
from applypilot.answers.conditionals import yes_followup_parent_count
from applypilot.answers.drafts import build_narrative_draft, is_optional_additional_information
from applypilot.answers.narrative_controls import is_structured_choice_control
from applypilot.answers.response_policy import ResponsePolicy, authorize_response, load_response_policy
from applypilot.answers.standing import standing_consent_choice, standing_essay
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.autofill.account_gate import detect_account_gate, is_secret_field
from applypilot.autofill.application_scope import embedded_application_scope
from applypilot.autofill.conditional_explanation import ConditionalExplanation
from applypilot.autofill.country_authorization import CountryAuthorization
from applypilot.autofill.engine import _READ_SCRIPT
from applypilot.autofill.equivalents import one_offered
from applypilot.autofill.job_context import page_job_location
from applypilot.autofill.verified_choice import VerifiedChoice
from applypilot.copilot.groups import (
    SANCTIONS_FOLLOW_UP_REASON,
    SANCTIONS_PARENT_REASON,
    answer_groups,
    work_country_intent,
    work_location_intent,
)
from applypilot.decide import decide
from applypilot.decide.forms import FieldClassifier, FieldControl, answer_screening_question, rules_baseline
from applypilot.decide.forms.classifier import requests_code_sample, requests_completed_institution
from applypilot.decide.forms.eeo import choose_eeo_option, eeo_category
from applypilot.decide.forms.screening_facts import references_selected_country, selected_country_code
from applypilot.profile_v2 import (
    DocumentVariant,
    JobDocumentContext,
    ProfileV2,
    migrate_legacy_profile,
    select_documents,
)
from applypilot.recipes import match_recipe
from applypilot.tracker import ApplicationRecord, ApplicationTracker, CapturedAnswer
from applypilot.tracker import FieldState as TrackedField
from applypilot.tracker.store import canonicalize_url

from .consents import ConsentHold, classify_consent
from .settings import CopilotSettings


_EMBEDDED_STARTUP_TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class JobContext:
    url: str
    employer: str
    title: str
    requisition_id: str = ""
    description: str = ""
    location: str | None = None
    # Where this posting was found (his spreadsheet row's source); it answers "how did you hear
    # about us" for this job ahead of his standing answer (review, 10-31 02:33).
    heard_from: str = ""
    source_binding: Any = None


@dataclass(frozen=True)
class FieldProposal:
    field_id: str
    label: str
    selector: str
    frame_url: str
    slot: str
    state: str
    reason: str
    required: bool
    value: Any = None
    confidence: float = 0.0
    options: tuple[str, ...] = ()
    suggested_value: Any = None
    control_type: str = ""
    group_id: str = ""
    group_required: bool = False
    answer_context_key: str = ""
    context_text: str = ""
    option_label: str = ""
    option_value: str = ""
    # 1 verified, 2 derived/inferred, 3 drafted, 4 default, 5 ask once.
    # Autonomous inferences also require exact-context provenance below.
    tier: int = 0
    source_fact_ids: tuple[str, ...] = ()
    autonomous_response: dict[str, Any] | None = None
    conditional_parent_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class FormPlan:
    job: JobContext
    fields: tuple[FieldProposal, ...]
    recipe: str | None
    profile_digest: str
    source_fact_digest: str = ""
    documents: dict[str, Any] = dataclass_field(default_factory=dict)
    application_binding: dict[str, Any] = dataclass_field(default_factory=dict)
    holds: tuple[ConsentHold, ...] = ()
    schema_version: str = "applypilot.copilot-plan.v1"
    narrative_fact_digest: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        for field in data["fields"]:
            if not field["conditional_parent_ids"]:
                field.pop("conditional_parent_ids")
        data["counts"] = {state: sum(f.state == state for f in self.fields) for state in ("ready", "held_for_approval", "needs_review", "skipped")}
        data["holds"] = [asdict(hold) for hold in self.holds]
        unresolved = {f.field_id for f in self.fields if f.required and f.state != "held_for_approval" and (
            f.state != "ready" or (f.control_type in {"checkbox", "radio"} and f.value is not True)
        )}
        groups = {f.group_id for f in self.fields if f.group_id and f.group_required}
        for group in groups:
            members = [f for f in self.fields if f.group_id == group]
            if not any((f.state == "ready" and f.value is True) or f.state == "held_for_approval" for f in members):
                unresolved.add(members[0].field_id)
        data["required_unresolved"] = sorted(unresolved)
        data["submission_authorized"] = False
        data["sha256"] = digest(data)
        return data

    def approved_hold_values(self, approval: Mapping[str, Any]) -> dict[str, Any]:
        """Validate and expose hold writes from an exact-plan approval record."""
        payload = self.to_dict()
        binding = approval.get("copilot_plan_digest", approval.get("plan_digest"))
        if binding != payload["sha256"]:
            raise ValueError("consent approval belongs to another form plan")
        choices = approval.get("consent_holds")
        if not isinstance(choices, Mapping):
            raise ValueError("consent approval must list held field ids and choices")
        known = {hold.field_id: hold for hold in self.holds}
        if set(choices) != set(known):
            raise ValueError("consent approval must match every held field id exactly")
        result: dict[str, Any] = {}
        radio_choices: dict[str, Any] = {}
        for field_id, choice in choices.items():
            hold = known[field_id]
            field = next(item for item in self.fields if item.field_id == field_id)
            checkbox_boolean = field.control_type == "checkbox" and isinstance(choice, bool)
            if choice is None or (hold.options and choice not in hold.options and not checkbox_boolean):
                raise ValueError(f"invalid approved consent choice for {field_id}")
            if not hold.options and not isinstance(choice, bool):
                raise ValueError(f"invalid approved consent choice for {field_id}")
            if field.control_type == "radio":
                group = field.group_id or field.field_id
                previous = radio_choices.setdefault(group, choice)
                if previous != choice:
                    raise ValueError(f"radio consent group {group} must have one approved choice")
            else:
                result[field_id] = choice
        for group, choice in radio_choices.items():
            members = [field for field in self.fields
                       if field.control_type == "radio" and (field.group_id or field.field_id) == group]
            wanted = str(choice).strip().casefold()
            matches = [field for field in members if wanted in {
                field.option_label.strip().casefold(), field.option_value.strip().casefold(),
            }]
            if len(matches) != 1:
                raise ValueError(f"approved radio choice for {group} must match exactly one option")
            selected = matches[0].field_id
            result.update({field.field_id: field.field_id == selected for field in members})
        return result


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode()).hexdigest()


def load_profile(value: Mapping[str, Any]) -> ProfileV2:
    return ProfileV2.model_validate(value) if "schema_version" in value else migrate_legacy_profile(dict(value))


def reviewed_navigation(official_url: str, observed_url: str, reviewed_url: str | None,
                        evidence_path: Path | None) -> dict[str, Any]:
    """Bind an explicitly reviewed Apply destination without rewriting job identity."""
    from applypilot.workflow import WorkflowError
    from applypilot.workflow import canonicalize_url as public_url
    try:
        official, observed = public_url(official_url), public_url(observed_url)
        reviewed = public_url(reviewed_url) if reviewed_url else None
    except WorkflowError as exc:
        raise ValueError("application navigation requires public HTTP(S) URLs without credentials") from exc
    if observed == official and reviewed_url is None and evidence_path is None:
        return {}
    if reviewed != observed or evidence_path is None:
        raise ValueError("different application URL requires --reviewed-application-url matching the snapshot and --navigation-evidence")
    evidence_path = evidence_path.expanduser().resolve()
    if not evidence_path.is_file() or evidence_path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("navigation evidence must be a local file of at most 10 MiB")
    return {"kind": "reviewed_apply_navigation", "official_url": official, "application_url": observed,
            "evidence_path": str(evidence_path), "evidence_sha256": hashlib.sha256(evidence_path.read_bytes()).hexdigest()}


def confirmed_profile(value: dict[str, Any], ledger: dict[str, Any]) -> dict[str, Any]:
    """Remove rejected/unknown profile leaves before any migration or plan."""
    confirmed = {row["fact_id"] for row in ledger["records"] if row["state"] == "confirmed"}
    def visit(item: Any, path: str) -> Any:
        if isinstance(item, dict):
            return {key: visit(child, f"{path}.{key}" if path else key) for key, child in item.items()}
        if isinstance(item, list):
            return [visit(child, f"{path}.{index}") for index, child in enumerate(item)]
        return item if "profile." + path in confirmed else None
    return visit(value, "")


def answer_context(job_url: str, field: FieldState) -> str:
    """Bind approvals to one field or an explicitly discovered choice group."""
    identity = field.group_id or field.stable_key or field.field_id
    frame = urlsplit(field.frame_url)
    frame_surface = f"{frame.scheme}://{frame.netloc}{frame.path}"
    return digest([canonicalize_url(job_url), frame_surface, field.frame_index, identity,
                   field.section_heading, " ".join(field.nearby_text.split())])


def _review_pending(profile: ProfileV2, path: str) -> bool:
    return any(path == p or path.startswith(p + ".") or p.startswith(path + ".")
               for raw in profile.review_required for p in (raw.removeprefix("profile."),))


def _profile_value(profile: ProfileV2, slot: str) -> Any:
    if _review_pending(profile, slot):
        return None
    if slot.startswith("contact."):
        key = slot.split(".", 1)[1]
        if key == "phone_country_code":
            key = "phone"
        if key in {"city_region", "location"}:
            keys = ("city", "region") if key == "city_region" else ("city", "region", "country")
            if all(not _review_pending(profile, "contact." + item) and getattr(profile.contact, item) for item in keys):
                return ", ".join(getattr(profile.contact, item) for item in keys)
            return None
        if key == "full_address":
            parts = [profile.contact.address_line, profile.contact.city,
                     " ".join(filter(None, (profile.contact.region, profile.contact.postal_code))), profile.contact.country]
            if any(_review_pending(profile, "contact." + item) for item in ("address_line", "city", "region", "postal_code")):
                return None
            return ", ".join(part for part in parts if part) if profile.contact.address_line and profile.contact.city else None
        key = "address_line" if key == "address" else key
        return getattr(profile.contact, key, None)
    if slot.startswith("links."):
        label = slot.split(".", 1)[1]
        if label == "github_username":
            value = _profile_value(profile, "links.github")
            if value:
                parsed = urlsplit(value)
                parts = parsed.path.strip("/").split("/")
                if parsed.hostname == "github.com" and len(parts) == 1 and parts[0]:
                    return parts[0]
            return None
        links = [str(link.url) for link in profile.links if link.label.casefold() == label]
        if label == "twitter":
            links = [str(link.url) for link in profile.links if link.label.casefold() in {"x", "twitter"}]
        if label == "website" and not links:
            links = [str(link.url) for link in profile.links if link.label.casefold() in {"portfolio", "website"}]
        return links[0] if len(links) == 1 else None
    if slot.startswith("education.") and len(profile.education) == 1:
        education = profile.education[0]
        key = slot.removeprefix("education.")
        attribute = {"school": "institution", "discipline": "field_of_study"}.get(key, key)
        if _review_pending(profile, f"education.0.{attribute}"):
            return None
        return getattr(education, attribute, None)
    if slot in {"employment.company", "employment.title"}:
        current = [item for item in profile.experience if item.current is True]
        if len(current) == 1:
            return getattr(current[0], "organization" if slot.endswith("company") else "title")
    if slot == "availability.notice_period" and not _review_pending(profile, "start_date.notice_period_days"):
        days = profile.start_date.notice_period_days
        if days is None:
            return None
        weeks, rest = divmod(days, 7)
        return f"{days} days" if rest or not weeks else f"{weeks} week{'s' if weeks > 1 else ''}"
    return None


_ABOUT_A_LOCATION = re.compile(r"\b(?:authori[sz]ed|sponsor\w*|eligib\w*|willing|open to|relocat\w*|previous (?:response|answer)|you selected)\b", re.I)
_OTHER_COUNTRY_DETAIL = re.compile(r"""^\s*if you (?:selected|chose) ["“']?other\b""", re.I)


def _country_followup(fields: list[FieldState], parent: FieldState) -> tuple[FieldState, FieldState | None] | None:
    """Find one adjacent country-dependent question, optionally after Other details."""
    if (parent.control_type not in {"custom-dropdown", "select", "select-one"}
            or not work_country_intent(parent.label)):
        return None
    start = fields.index(parent) + 1
    following = fields[start:start + 2]
    intermediate = None
    if (following and following[0].control_type in {"text", "textarea"} and not following[0].required
            and _OTHER_COUNTRY_DETAIL.search(following[0].label)):
        intermediate = following.pop(0)
    if (following and following[0].control_type == "button-choice"
            and references_selected_country(following[0].label)):
        return following[0], intermediate
    return None


# A school typeahead ("Please select your current school") shares the location markup.
_NAMES_A_SCHOOL = re.compile(r"\b(?:school|university|college|institution)\b", re.I)
_OPTIONAL_PORTFOLIO_LINK = re.compile(
    r"\bportfolio\s*(?:or|/)\s*(?:other|additional)\s+(?:websites?|links?)\b", re.IGNORECASE,
)
_PROJECT_SHOWCASE_ALTERNATIVE = re.compile(
    r"(?:if you have (?:a |your )?)?portfolio(?:, github,? or other project showcases?| or github)"
    r"(?:, (?:please )?(?:share|provide) a link(?: below)?| (?:link|url))?",
)
_PORTFOLIO_ONLY = re.compile(
    r"portfolio(?: link| url)?|(?:please )?(?:share|provide) (?:a link to your portfolio|your (?:project )?portfolio(?: link| url)?)",
)
# Keying rule 2.2: a follow-up that depends on another answer ("If yes…", "(if different…", "if any",
# "if applicable", or the text box that specifies an "Other" choice).
_CONDITIONAL_FOLLOW_UP = re.compile(
    r"^\s*if (?:you (?:chose|selected|picked|answered|checked)|(?:you )?(?:other|yes|no|not|so|applicable)\b)"
    r"|\(if different|\bif (?:any|applicable)\b|^\s*other\s*[:(\-–]|\bif other\b"
    r"|\bother\b[^.?]{0,25}\b(?:please )?(?:specify|explain)\b|\b(?:please )?specify\b[^.?]{0,25}\bother\b", re.I)
_LEGAL = re.compile(r"\b(certify|certification|attest|consent|agree|acknowledge|i understand|arbitration|privacy|terms|signature|opt[ -]?in|sms|text messages?|whats\s*app|marketing|newsletters?|job alerts?|talent community|ssn|social security|password)\b", re.I)
_SENSITIVE = re.compile(r"\b(gender|race|ethnic\w*|hispanic|latin[oa]x?|indigenous|pronouns?|veteran\w*|disabil\w*|citizen\w*|religion|sexual|date of birth|marital|pregnan\w*)\b", re.I)
_JOB_SPECIFIC_SUBMISSION = re.compile(
    r"\b(submission|exercise|assignment|take[ -]?home|work sample|writing sample|case stud(?:y|ies))\b",
    re.I,
)


def _field_category(slot: str, text: str, control_type: str) -> str:
    """Map a classified field to the stable applicant-facing exclusion groups."""
    if _LEGAL.search(text):
        return "consent"
    if re.search(r"\b(gender|race|ethnic\w*|hispanic|veteran\w*|disabil\w*)\b", text, re.I):
        return "eeo"
    if slot.startswith("contact."):
        return "contact"
    if slot.startswith("links."):
        return "links"
    if slot.startswith("education."):
        return "education"
    if slot.startswith("employment.") or slot.startswith("experience."):
        return "experience"
    if slot.startswith("documents.") or control_type == "file":
        return "documents"
    if re.search(r"\b(work authori[sz]|sponsor|citizen|visa)\b", text, re.I):
        return "work_authorization"
    if not is_structured_choice_control(control_type) and (
            control_type == "textarea"
            or re.search(r"^(?:please\s+)?(?:tell|describe|explain|why|how|share|let)\b", text, re.I)):
        return "narrative"
    return "screening"


_STANDING_ATTESTATION = "standing consent answer (attestation)"
# A second address the profile does not have; it never repeats the primary one.
# Rule 2.4: an alternate email, a university or school one included, is the applicant's own to give.
_SECOND_EMAIL = re.compile(r"\b(alternat\w*|secondary|backup|additional|other|university|school|college|student)\b.*\be-?mail\b", re.I)
# An email box for a newsletter or marketing updates is a subscription the
# applicant never asked for, not the application's contact address.
_EMAIL_SUBSCRIPTION = re.compile(
    r"\bnewsletters?\b|\bsubscri(?:be|ption)\b|\bmarketing\b|\b(?:industry|product|company)\s+(?:insights|updates|news)\b", re.I)


def _already_unticked(engine: Any, field: FieldState) -> bool:
    """Whether a checkbox reads back unticked now; unreadable counts as not known."""
    try:
        return engine._frame(field).evaluate(_READ_SCRIPT, [field.selector]).get("value") is False
    except Exception:
        return False


def _social_link_slot(field: FieldState) -> str | None:
    """Recognize an applicant's X/Twitter field without mapping company links."""
    if field.control_type not in {"text", "url"}:
        return None
    label = " ".join(field.label.split())
    if re.search(r"\b(?:company|employer|organization|organisation|corporate)\b", label, re.I):
        return None
    twitter = re.search(r"\btwitter\b", label, re.I)
    x_profile = re.search(r"\bX\b(?:\s*\([^)]*twitter[^)]*\))?\s*(?:profile|url|link|account)?\b", label, re.I)
    found = twitter or x_profile
    # G4b: one field listing several sites ("GitHub/Portfolio/Twitter") takes the site it names first.
    other = re.search(r"\b(?:github|linkedin|portfolio|website)\b", label, re.I)
    if found and not (other and other.start() < found.start()):
        return "links.twitter"
    return None


def _project_showcase_slots(field: FieldState) -> tuple[str, ...]:
    """Recognize a link request that explicitly accepts the applicant's portfolio or GitHub."""
    if field.control_type not in {"text", "url"} or field.options or field.history_group:
        return ()
    label = " ".join(field.label.casefold().split()).rstrip(" .?!:*✱")
    if _PROJECT_SHOWCASE_ALTERNATIVE.fullmatch(label):
        return ("portfolio", "github")
    if _PORTFOLIO_ONLY.fullmatch(label):
        return ("portfolio",)
    return ()


def _project_showcase_value(profile: ProfileV2, slots: tuple[str, ...]) -> tuple[str, str | None]:
    for slot in slots:
        labels = {"portfolio", "project showcase"} if slot == "portfolio" else {"github"}
        if _review_pending(profile, f"links.{slot}"):
            continue
        values = {str(link.url) for index, link in enumerate(profile.links)
                  if link.label.strip().casefold() in labels and not _review_pending(profile, f"links.{index}")}
        if slot == "github":
            values = {value for value in values
                      if (url := urlsplit(value)).hostname in {"github.com", "www.github.com"} and url.path.strip("/")}
        if len(values) == 1:
            return f"links.{slot}", next(iter(values))
    return f"links.{slots[0]}", None



def _education_semantics(field: FieldState, *, repeated_block: bool = False) -> tuple[str, str | None] | None:
    """Recognize an education child only when its surrounding block says so."""
    if requests_completed_institution(field.label):
        return None
    context = " ".join((field.section_heading, field.nearby_text, field.name, field.control_id))
    education = repeated_block or bool(re.search(r"\beducation\b|education\s*\[\s*\d+\s*\]", context, re.I))
    employment = bool(re.search(r"\b(?:employment|experience|work history)\b", context, re.I))
    if not education or employment:
        return None
    label = field.label.strip().casefold().rstrip(" *:")
    if re.search(r"\b(?:school|institution|university|college)\b", label):
        return "education.school", None
    if re.search(r"\b(?:discipline|field of study|major)\b", label):
        return "education.discipline", None
    if re.search(r"\bdegree\b", label):
        return "education.degree", None
    if field.control_type == "checkbox" and re.search(
            r"^(?:still (?:a )?student|currently (?:a )?student|current(?:ly)? (?:enrolled|attending|studying))\b", label):
        return "education.current", None
    match = re.search(r"\b(start|end)\s*(?:date)?\s*(month|year)?\b", label)
    if match and (match.group(2) or re.search(r"\b(?:start|end) date$", label)):
        # A bare "End Date" menu says by its options whether it takes the month or the year.
        months = {date(2000, number, 1).strftime("%B").casefold() for number in range(1, 13)}
        offered = [str(option).strip().casefold() for option in field.options]
        component = match.group(2) or ("month" if any(option in months for option in offered) else
                                       "year" if offered and sum(bool(re.fullmatch(r"(?:19|20)\d\d", o)) for o in offered) > len(offered) / 2
                                       else None)
        if component:
            return f"education.{match.group(1)}_date", component
    return None


def _education_value(profile: ProfileV2, slot: str, component: str | None) -> Any:
    if len(profile.education) != 1:
        return None
    if slot == "education.current":
        # Section 3: currently enrolled in the degree he is pursuing.
        education = profile.education[0]
        return education.current if education.current is not None else (
            education.end_date >= date.today() if education.end_date else None)
    value = _profile_value(profile, slot)
    if value is None:
        return None
    if slot == "education.degree":
        return value  # the engine commits it, or one reviewed equivalent, against the offered options
    if component == "month":
        return value.strftime("%B")
    if component == "year":
        return str(value.year)
    return value


def _hold_certification(proposal: FieldProposal) -> FieldProposal:
    return replace(proposal, state="held_for_approval", value=None,
                   reason="certification is his to tick when he reviews the form")


def _held_observed_plan(fields: Iterable[FieldState], profile: ProfileV2, job: JobContext, reason: str) -> FormPlan:
    """Retain blocked native observations without invoking a planner or model."""
    proposals = []
    for field in fields:
        if is_secret_field(field):
            continue
        grouped = field.control_type in {"radio", "checkbox"} and bool(field.group_id)
        label = field.section_heading if grouped and field.section_heading else field.label
        if not grouped and field.section_heading and field.section_heading.casefold() not in label.casefold():
            label = field.section_heading + ": " + label
        proposals.append(FieldProposal(
            field.field_id, label, field.selector, field.frame_url, "unknown", "needs_review", reason,
            field.required, options=field.options, control_type=field.control_type,
            group_id=field.group_id, group_required=field.group_required, context_text=field.nearby_text,
            option_label=field.label, option_value=field.option_value,
        ))
    return FormPlan(job, tuple(proposals), None, digest(profile.model_dump(mode="json")))


def _audit_semantics(field: FieldState) -> tuple[Any, ...]:
    # Committed picker/upload values can render into their labels and options.
    if field.control_type in {"custom-dropdown", "file"}:
        return (field.control_type, field.section_heading, field.required, field.group_required)
    if field.control_type == "multi-select":
        return (field.control_type, field.label, field.section_heading,
                field.required, field.group_required, " ".join(field.nearby_text.split()))
    return (field.control_type, field.label, field.section_heading, field.options,
            field.required, field.group_required, " ".join(field.nearby_text.split()))


def _status_choices(field: FieldState, fields: Iterable[FieldState]) -> tuple[str, ...]:
    if field.control_type != "radio":
        return field.options
    if not field.group_id or not field.section_heading:
        return ()
    peers = [peer for peer in fields if peer.frame_index == field.frame_index and peer.group_id == field.group_id]
    if (any(peer.control_type != "radio" or peer.frame_url != field.frame_url
            or peer.section_heading != field.section_heading for peer in peers)
            or len({peer.field_id for peer in peers}) != len(peers)
            or len({peer.selector for peer in peers}) != len(peers)
            or len({peer.name for peer in peers if peer.name}) > 1):
        return ()
    return tuple(peer.label for peer in peers)


class _ConvergedAudits:
    """Keep one current proof without transferring claims between native realms."""

    def __init__(self) -> None:
        self.history: list[Any] = []
        self.current: dict[str, tuple[Any, Any]] = {}
        self.conflicts: set[str] = set()
        self.retired: set[int] = set()

    @staticmethod
    def _identity(field: FieldState) -> tuple[Any, ...]:
        return (field.field_id, field.frame_index, field.frame_url, field.selector,
                field.stable_key or field.field_id, field.tag, field.name, field.control_id,
                field.field_role, field.group_id, field.option_value, field.history_group,
                field.history_index, _audit_semantics(field))

    def add(self, engine: Any, audit: Any) -> Any:
        from applypilot.autofill import FieldAction, FieldStatus

        self.history.append(audit)
        identifier = audit.field.field_id
        previous = self.current.get(identifier)
        if previous is not None:
            owner, old = previous
            try:
                same = (owner is engine and self._identity(old.field) == self._identity(audit.field)
                        and engine.same_context(old.field, audit.field))
            except Exception:
                same = False
            if not same:
                self.conflicts.add(identifier)
        if identifier in self.conflicts:
            owner, old = previous
            audit = FieldAction(old.field, FieldStatus.FAILED, "control_context_changed_across_steps", old.expected)
            self.current[identifier] = (owner, audit)
        else:
            # A later failed read-back replaces an earlier success, too. Only
            # another positive read-back in this same bound context can recover.
            self.current[identifier] = (engine, audit)
        return audit

    def validate_step(self) -> frozenset[int] | None:
        """Capture positive live proofs before granting a Next transition."""
        from applypilot.autofill import FieldStatus

        current = self.finish()
        if self.conflicts or any(audit.status != FieldStatus.FILLED for audit in current):
            return None
        return frozenset(id(audit) for audit in current if id(audit) not in self.retired)

    def retire_step(self, validated: frozenset[int]) -> None:
        """Retire only the exact proofs checked before an authorized Next."""
        self.retired.update(validated)

    def finish(self) -> list[Any]:
        from applypilot.autofill import FieldAction, FieldStatus

        for identifier, (engine, audit) in self.current.items():
            if id(audit) in self.retired or audit.status != FieldStatus.FILLED:
                continue
            try:
                current = engine.same_context(audit.field, audit.field)
            except Exception:
                current = False
            if not current:
                self.conflicts.add(identifier)
                failure = FieldAction(audit.field, FieldStatus.FAILED,
                                      "control_context_changed_after_audit", audit.expected)
                self.history.append(failure)
                self.current[identifier] = (engine, failure)
        return [audit for _engine, audit in self.current.values()]


class FormAssistant:
    """Connect field understanding, profile facts, saved answers, and tracking.

    Plans contain proposals, never a claim that values were written. Only the
    browser engine's read-back results can be called filled. No submission or
    account creation is delegated only to an explicitly supplied, exact-job
    approval-bound account helper.
    """
    def __init__(self, *, answer_bank: AnswerBank | None = None, settings: CopilotSettings | None = None,
                 assisted: Any | None = None, response_policy: ResponsePolicy | None = None,
                 app_dir: Path | None = None) -> None:
        self.answer_bank = answer_bank or AnswerBank()
        self.settings = settings or CopilotSettings()
        self.classifier = FieldClassifier()
        # Review-only assisted proposals are separate from the applicant's
        # explicit autonomous response policy.
        self.assisted = assisted
        self.response_policy = response_policy
        self.app_dir = Path(app_dir) if app_dir is not None else None

    def _response_policy(self) -> ResponsePolicy:
        if not self.settings.automatic_application_answers:
            return ResponsePolicy()
        app_dir = self.app_dir or getattr(self, "policy_app_dir", None)
        if app_dir is None and self.answer_bank.path is not None:
            app_dir = self.answer_bank.path.parent
        if app_dir is None:
            from applypilot import config

            app_dir = config.APP_DIR
        policy = self.response_policy or load_response_policy(app_dir, settings=self.settings)
        if policy.enabled and policy.answer_bank_sha256 != self.answer_bank.fingerprint():
            return ResponsePolicy(reason="answer_bank_changed")
        return policy

    def _autonomous_plan(self, plan: FormPlan, observed: Iterable[FieldState], profile: ProfileV2,
                         policy: ResponsePolicy,
                         attestations: Mapping[str, ConsentHold],
                         conditional_parents: Mapping[str, tuple[str, ...]]) -> FormPlan:
        """Resolve applicant-authorized inferences without changing native write rules."""
        from applypilot.answers.autonomous import AutonomousResponse, propose_autonomous_response
        from applypilot.answers.standing import apply_copy_rules, violates_copy_rules

        native = {field.field_id: field for field in observed}
        proposals = {field.field_id: field for field in plan.fields}
        controls = tuple({**asdict(field), "question": proposals[field.field_id].label,
                          "option_label": proposals[field.field_id].option_label, "native_label": field.label,
                          "conditional_parent_ids": conditional_parents.get(field.field_id, ())}
                         for field in native.values())
        by_id = {field["field_id"]: field for field in controls}
        source_profile = profile.model_dump(mode="json")
        allowed_experience = apply_copy_rules(profile).experience
        # Preserve original fact indexes when copy rules remove a record.
        source_profile["experience"] = [record if item in allowed_experience else None
                                        for item, record in zip(profile.experience, source_profile["experience"])]
        instructions = policy.instructions
        resolved = []
        released_holds = set()
        for proposal in plan.fields:
            field = native[proposal.field_id]
            answer = None
            if proposal.field_id in attestations:
                hold = attestations[proposal.field_id]
                choice = standing_consent_choice(
                    hold.kind, getattr(profile.standing.consents, hold.kind, None),
                    hold.options, field.control_type,
                )
                if choice is not None and not _review_pending(profile, "standing.consents." + hold.kind):
                    answer = AutonomousResponse(
                        choice, "inferred", "Confirmed standing attestation consent applies to this application.",
                        ("standing.consents." + hold.kind,),
                    )
            elif (proposal.state == "needs_review" and not field.history_group
                  and proposal.reason not in {"excluded_by_settings", "outside_application_surface",
                                              "ambiguous_application_surfaces"}
                  and not references_selected_country(proposal.label)
                  and not work_country_intent(proposal.label)
                  and not requests_code_sample(proposal.label)
                  and not _project_showcase_slots(field)
                  and not proposal.reason.startswith("job-specific submission")):
                answer = propose_autonomous_response(
                    by_id[proposal.field_id], source_profile, asdict(plan.job),
                    instructions=instructions, all_fields=controls, today=date.today(),
                )
            if (answer is not None and answer.origin == "declined" and answer.value is False
                    and field.control_type == "radio"):
                resolved.append(replace(proposal, state="skipped", value=None, suggested_value=None, tier=0,
                                        reason="another radio option is selected for offered non-disclosure"))
                continue
            if (answer is not None and isinstance(answer.value, str)
                    and ((field.maxlength is not None and len(answer.value) > field.maxlength)
                         or violates_copy_rules(answer.value, profile.standing))):
                answer = None
            if answer is not None:
                candidate = replace(
                    proposal, state="ready", value=answer.value, suggested_value=None,
                    reason="autonomous response: " + answer.uncertainty,
                    tier=2 if answer.origin == "inferred" else 4,
                    confidence=0.0, source_fact_ids=answer.source_fact_ids,
                    conditional_parent_ids=conditional_parents.get(proposal.field_id, ()) if answer.value == "N/A" else (),
                )
                tag = authorize_response(asdict(candidate), policy=policy, profile=profile,
                                         job=plan.job, origin=answer.origin, uncertainty=answer.uncertainty)
                if tag is not None:
                    resolved.append(replace(candidate, autonomous_response=tag))
                    released_holds.add(proposal.field_id)
                    continue
            if (proposal.state == "needs_review" and not proposal.required and not proposal.group_required
                    and field.control_type in {"text", "textarea", "url", "select", "select-one", "custom-dropdown",
                                               "multi-select", "checkbox", "radio"}
                    and proposal.reason not in {"outside_application_surface", "ambiguous_application_surfaces"}):
                proposal = replace(proposal, state="skipped", value=None, suggested_value=None, tier=0,
                                   reason="unknown optional answer left blank under applicant response policy")
            resolved.append(proposal)
        return replace(plan, fields=tuple(resolved),
                       holds=tuple(hold for hold in plan.holds if hold.field_id not in released_holds))

    def _country_approval_current(self, proof: CountryAuthorization, approved: FieldProposal) -> bool:
        saved = self.answer_bank.lookup(approved.field_id, approved.label,
                                        context_key=approved.answer_context_key, choices=approved.options)
        return saved is not None and saved.value == proof.country

    def plan(
        self, fields: Iterable[FieldState], profile: ProfileV2, job: JobContext,
        *, source_fact_digest: str = "", documents: Iterable[DocumentVariant] = (),
        _conditional_parents: Mapping[str, tuple[str, ...]] | None = None,
        _selected_countries: Mapping[str, str] | None = None,
    ) -> FormPlan:
        original_profile = profile
        response_policy = self._response_policy()
        if self.assisted is not None and not response_policy.enabled:
            profile = self.assisted.profile(profile)
        if job.heard_from.strip():
            profile = profile.model_copy(update={"screening": profile.screening.model_copy(
                update={"referral_source": job.heard_from.strip()})})  # this job only, in memory
        recipe = match_recipe(job.url)
        # Authentication responses are applicant-only and must not enter plans,
        # answer-bank lookups, tracker records, or logs.
        fields = [field for field in fields if not is_secret_field(field)]
        application_scope = embedded_application_scope(fields)
        if recipe is None:
            embedded = [match_recipe(field.frame_url) for field in fields]
            matches = {item.name: item for item in embedded if item is not None}
            recipe = next(iter(matches.values())) if len(matches) == 1 else None
        results: list[FieldProposal] = []
        # Some Greenhouse renderers omit the section heading from every child,
        # but give one repeated block a shared numeric suffix.  A School anchor
        # establishes that suffix as education; labels still determine slots.
        education_indexes = {
            match.group(1)
            for field in fields
            if re.search(r"\bschool\b", field.label, re.I)
            and (match := re.search(r"--(\d+)$", field.control_id))
        }
        group_answers = answer_groups(fields, profile)
        held_group_ids = {
            field.group_id for field in fields if field.group_id and _LEGAL.search(
                " ".join((field.section_heading, field.label, field.nearby_text))
            )
        }
        holds: list[ConsentHold] = []
        standing_attestations: dict[str, ConsentHold] = {}
        profile_data = profile.model_dump(mode="json")
        variants = list(documents)
        selection = select_documents(
            JobDocumentContext(job_id=job.url, title=job.title), variants,
            decision_model=lambda _job, labels: _rank_labels(job.description or job.title, labels),
        )
        selected = {variant.kind.value: variant for variant in variants if variant.document_id in {selection.resume_id, selection.cover_letter_id}}
        if self.settings.tailor_resume and "resume" in selected:
            # This job's tailored copy of the same résumé, or the résumé itself on any failure.
            from applypilot.resume_tailor.hook import tailored_variant
            contact = profile.contact
            selected["resume"] = tailored_variant(
                selected["resume"], url=job.url, title=job.title, description=job.description, employer=job.employer,
                applicant_name=contact.full_name or f"{contact.first_name or ''} {contact.last_name or ''}")
        document_bindings = {}
        for kind, variant in selected.items():
            path = Path(variant.path).expanduser()
            if path.is_file():
                document_bindings[kind] = {"document_id": variant.document_id, "path": str(path.resolve()), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        for field in fields:
            grouped = field.control_type in {"radio", "checkbox"} and bool(field.group_id)
            question = field.section_heading if grouped and field.section_heading else field.label
            if not grouped and field.section_heading and field.section_heading.casefold() not in question.casefold():
                question = field.section_heading + ": " + question
            choices = field.options or ((field.label,) if field.control_type == "checkbox" else ())
            if application_scope is not None and (field.frame_index, field.frame_url) not in application_scope:
                results.append(FieldProposal(
                    field.field_id, question, field.selector, field.frame_url, "unknown", "needs_review",
                    "ambiguous_application_surfaces" if not application_scope else "outside_application_surface",
                    field.required, options=choices, control_type=field.control_type,
                    group_id=field.group_id, group_required=field.group_required,
                    context_text=field.nearby_text, option_label=field.label, option_value=field.option_value,
                ))
                continue
            extra_site_choice = (field.control_type in {"text", "url", "textarea"}
                                 and bool(_OPTIONAL_PORTFOLIO_LINK.search(question)))
            showcase_slots = _project_showcase_slots(field)
            answer_binding = answer_context(job.url, field)
            control = FieldControl(
                label=question, name=field.name, control_id=field.control_id,
                placeholder=field.placeholder, control_type=field.control_type,
                options=choices, section_heading=field.section_heading,
                nearby_text=field.nearby_text,
            )
            rule = rules_baseline(control)
            model = self.classifier.classify(control)
            slot = rule.slot if rule.slot != "unknown" else model.slot
            confidence = rule.confidence if rule.slot != "unknown" else model.confidence
            social_slot = _social_link_slot(field)
            if social_slot is not None:
                slot, confidence = social_slot, 0.99
            repeated = re.search(r"--(\d+)$", field.control_id)
            education_semantics = _education_semantics(
                field, repeated_block=bool(repeated and repeated.group(1) in education_indexes),
            )
            history_date = bool(
                re.search(r"\b(?:start|end)\s*(?:date)?\s*(?:month|year)\b", field.label, re.I)
                and re.search(r"\b(?:education|employment|experience|work history)\b", " ".join(
                    (field.section_heading, field.nearby_text, field.name, field.control_id)
                ), re.I)
            )
            if education_semantics is not None:
                slot, confidence = education_semantics[0], 0.99
            value: Any = None
            reason = "no confirmed profile mapping"
            state = "needs_review"
            reviewed_text = question + (" " + field.nearby_text if grouped or showcase_slots else "")
            job_specific_submission = bool(
                field.control_type in {"text", "url"} and _JOB_SPECIFIC_SUBMISSION.search(reviewed_text)
            )
            native_question = field.section_heading if grouped and field.section_heading else field.label
            dependent_country = references_selected_country(native_question)
            selected_country = (_selected_countries or {}).get(field.field_id)
            screening_answer = answer_screening_question(
                control, profile_data, classifier=self.classifier, job_location=job.location,
                job_description=job.description, native_question=native_question, selected_country=selected_country,
            )
            # Provider suggestions do not exist during planning.  A complete,
            # reviewed profile location authorizes typing only; the engine must
            # still observe and commit exactly one city/region suggestion.
            # "Location", "Location (required)" or a board's "Location *1a2b3c4d".
            label_core = re.sub(r"\s*\(required\)|\s+[0-9a-f]{8}$", "", " ".join(field.label.split()), flags=re.I)
            plain_location = (
                field.control_type in {"location-autocomplete", "custom-dropdown", "text"}
                and label_core.casefold().rstrip(" *✱:") in {"location", "current location"}
            )
            # A question about a place ("authorized to work in the location(s) you selected?")
            # shares the typeahead markup but never takes the applicant's location.
            location_question = bool(_ABOUT_A_LOCATION.search(field.label) or _NAMES_A_SCHOOL.search(field.label)
                                     or work_location_intent(question))
            if education_semantics is not None:
                value = _education_value(profile, *education_semantics)
                if value is not None and str(value).strip():
                    state, reason = "ready", "explicit reviewed single education entry"
            elif (field.control_type == "location-autocomplete" or plain_location) and not location_question:
                slot, confidence = "contact.location", 0.99
            # Attestations and consents never take a screening answer.
            legal_match = bool(_LEGAL.search(reviewed_text))
            group_consent_hold = field.group_id in held_group_ids
            if education_semantics is not None:
                pass
            elif history_date or requests_completed_institution(field.label):
                slot, confidence = "unknown", 0.0
            elif (field.control_type == "location-autocomplete" or plain_location) and not location_question:
                # Free text takes the city alone (keying rules 1.5 and section 3's City row);
                # a typeahead still needs the full place to pick one suggestion.
                value = _profile_value(profile, "contact.city" if field.control_type == "text" else "contact.location")
                if value:
                    state, reason = "ready", "explicit reviewed profile location"
            elif social_slot is not None:
                value = _profile_value(profile, social_slot)
                if value:
                    state, reason = "ready", "exactly one applicant X/Twitter profile link"
            elif legal_match or group_consent_hold:
                # A consent asked only through its options ("Phone Number": "Yes - I consent to receiving
                # text messages" / "No - …") is read from those options.
                hold = classify_consent(
                    field.field_id, reviewed_text + (" " + " ".join(choices) if grouped else ""),
                    required=field.required, options=choices, control_type=field.control_type,
                )
                standing_choice = None
                if hold is not None and not _review_pending(profile, "standing.consents." + hold.kind):
                    standing_choice = standing_consent_choice(
                        hold.kind, getattr(profile.standing.consents, hold.kind, None), hold.options, field.control_type,
                    )
                if standing_choice is not None:
                    value, state = standing_choice, "ready"
                    reason = _STANDING_ATTESTATION if hold.kind == "attestation" else "standing consent answer"
                    if hold.kind == "attestation":
                        standing_attestations[field.field_id] = hold
                elif hold is not None:
                    state = "held_for_approval"
                    reason = "consent choice requires exact-job approval"
                    holds.append(hold)
                elif group_consent_hold:
                    state = "held_for_approval"
                    reason = "group contains a consent choice requiring exact-job approval"
                else:
                    reason = "applicant must review this question explicitly"
            elif requests_code_sample(reviewed_text if showcase_slots else question) \
                    and field.control_type in {"text", "url", "textarea"}:
                slot, confidence = "unknown", 0.0
                reason = "code samples require an exact-context user-approved example"
            elif showcase_slots:
                if _CONDITIONAL_FOLLOW_UP.search(field.nearby_text):
                    reason = "conditional follow-up answered only after its parent's trigger choice"
                else:
                    slot, value = _project_showcase_value(profile, showcase_slots)
                    if value is not None:
                        state, reason, confidence = "ready", "explicit reviewed profile showcase link", 0.99
                    else:
                        reason = "project showcase requires a confirmed matching applicant link"
            elif work_location_intent(question):
                # The authored question controls the interpretation even when
                # the provider reuses an id such as "country" for dial codes.
                slot, confidence = "unknown", 0.0
                reason = ("work-country intent requires an exact-job answer" if work_country_intent(question)
                          else "work-location intent requires an exact-job answer")
            elif screening_answer.state == "filled" and not history_date:
                slot, confidence = screening_answer.slot, screening_answer.confidence
                value, reason, state = screening_answer.value, screening_answer.reason, "ready"
                if field.control_type == "multi-select" and isinstance(value, str):
                    value = [value]  # A13: a multi-select takes the first real option only
            elif _SENSITIVE.search(reviewed_text):
                reason = "applicant must review this question explicitly"
                category = eeo_category(question)
                eeo_option = (
                    None if category is None or _review_pending(profile, f"eeo.{category}")
                    else choose_eeo_option(question, choices, profile.eeo)
                )
                if eeo_option is not None:
                    value = (field.label.strip().casefold() == eeo_option.strip().casefold() or
                             field.option_value.strip().casefold() == eeo_option.strip().casefold()) \
                        if field.control_type in {"radio", "checkbox"} else eeo_option
                    state, reason = "ready", "explicit EEO profile preference"
            elif rule.slot.startswith("screening.") or rule.slot == "education.graduation_date":
                answer = screening_answer
                value, reason = answer.value, answer.reason
                state = "ready" if answer.state == "filled" else "needs_review"
            elif not field.required and extra_site_choice:
                reason = "optional extra website needs an explicit approved choice"
            elif not is_structured_choice_control(field.control_type) and (
                  (field.control_type == "textarea" and slot != "contact.address")
                  or is_optional_additional_information(question, required=field.required)
                  or re.search(r"^(?:please\s+)?(?:tell|describe|explain|why|how|share|let)\b|\b(referral|referred|referrer|previously applied|if different)\b", question, re.I)):
                reason = "narrative or third-party context requires an explicit answer"
                essay = (standing_essay(question, profile.standing, employer=job.employer, title=job.title,
                                        required=field.required)
                         if field.control_type in {"textarea", "text"} else None)
                if essay is not None:
                    value, state, reason = essay, "ready", "standing answer template"
            elif slot.startswith("documents.") or field.control_type == "file":
                reason = "document upload requires a reviewed job-bound document and explicit permission"
                kind = "cover_letter" if rule.slot == "documents.cover_letter" else "resume" if rule.slot == "documents.resume" else ""
                if kind == "cover_letter" and not field.required:
                    reason = "optional cover letter left blank (keying rule 1.6)"
                elif field.control_type == "file" and kind in document_bindings:
                    value, state, reason = document_bindings[kind]["path"], "ready", "reviewed job-bound document; upload still requires permission"
            # A model score can prioritize review; it cannot establish a fact.
            elif ((rule.slot != "unknown" and not history_date) or (slot == "contact.email" and not _SECOND_EMAIL.search(question))) \
                    and not (slot == "contact.email" and _EMAIL_SUBSCRIPTION.search(question)):
                # G3: a free-text "where are you (currently) located" takes the city alone (section 3's
                # City / current-location row), even when its label adds "(City, State)".
                value = _profile_value(profile, "contact.city" if slot == "contact.location"
                                       and field.control_type in {"text", "textarea"} else slot)
                if slot == "contact.email" and self.settings.use_application_email and self.settings.application_email.strip():
                    value = self.settings.application_email.strip()
                if value is not None and str(value).strip() and not str(value).startswith("YOUR_"):
                    state, reason = "ready", "explicit reviewed profile value"
            # Only a human-approved, exact-context answer can resolve these
            # questions. Similarity and generated proposals never can.
            hard_blocked = job_specific_submission or bool(re.search(r"\b(password|ssn|social security|bank account|credit card)\b", question, re.I))
            approved_native_choice = None
            # A reviewed extra-site choice can override its profile default,
            # while the existing legal and submission holds keep precedence.
            if (state != "held_for_approval"
                    and (state != "ready" or (extra_site_choice and not legal_match))
                    and not hard_blocked):
                saved = self.answer_bank.lookup(
                    field.field_id, question, context_key=answer_binding, choices=choices,
                )
                if saved is not None:
                    value, state, reason = saved.value, "ready", "exact-context user-approved answer"
                    if isinstance(saved.value, str):
                        approved_native_choice = saved.value
            # "If you chose Other above, please list where you heard about us" answers only its
            # parent's trigger choice; a fact for the parent never fills the follow-up.
            asked = field.section_heading if (grouped or not field.label.strip()) and field.section_heading else field.label
            if state in {"ready", "needs_review"} and (
                _CONDITIONAL_FOLLOW_UP.search(asked) or yes_followup_parent_count(asked) is not None
            ):
                value, state, reason = None, "needs_review", "conditional follow-up answered only after its parent's trigger choice"
            # An optional catch-all stays blank even when it mentions a fact ("…in reference to a start date"; rule 2.4).
            if state == "ready" and field.control_type in {"text", "textarea"} \
                    and is_optional_additional_information(question, required=field.required):
                value, state, reason = None, "needs_review", "optional catch-all left blank (keying rule 2.4)"
            if state == "ready" and field.control_type == "file" and not str(slot).startswith("documents."):
                # A file control takes a reviewed document, never a text answer.
                value, state, reason = None, "needs_review", "a file control takes only a reviewed document"
            source_fact_ids: tuple[str, ...] = ()
            if field.history_group and state != "held_for_approval" and not legal_match and not job_specific_submission:
                from applypilot.autofill.history import history_answer

                history = history_answer(field, profile)
                if history is not None:
                    slot, value = history.slot, history.value
                    source_fact_ids = (history.source,)
                    state = "ready" if value is not None and value != "" else "needs_review"
                    reason = "confirmed repeated profile record" if state == "ready" else "repeated profile fact requires review"
            if state == "ready" and field.options and field.control_type not in {"radio", "checkbox"}:
                if slot == "contact.phone_country_code":
                    phone = re.match(r"^\s*\+(\d+)", str(value))
                    offered = [(option, match.group(1)) for option in field.options
                               if (match := re.search(r"\+(\d{1,3})\b", option))]
                    codes = {code for _, code in offered if phone and phone.group(1).startswith(code)}
                    code = max(codes, key=len) if codes else None
                    matches = [option for option, offered_code in offered if offered_code == code]
                    if len(matches) > 1 and profile.contact.country:
                        country = profile.contact.country.strip().casefold()
                        country = "united states" if country.replace(".", "") in {"us", "usa", "united states of america"} else country
                        preferred = [option for option in matches if option.strip().casefold().startswith(country + " ")]
                        matches = preferred if len(preferred) == 1 else matches
                else:
                    # The profile's wording, then a reviewed equivalent ("Bachelor of
                    # Business Administration" where only "Bachelor's Degree" is offered).
                    offered_option = one_offered(value, field.options)
                    matches = [offered_option] if offered_option is not None else []
                if len(matches) == 1:
                    value = matches[0]
                else:
                    value, state, reason = None, "needs_review", "confirmed value is not one exact offered option"
            if state == "ready" and field.control_type == "radio" and not isinstance(value, bool):
                if str(value).strip().casefold() in {field.label.strip().casefold(), field.option_value.strip().casefold()}:
                    value = True
                else:
                    value, state, reason = None, "skipped", "another radio option is selected by the confirmed answer"
            if state == "ready" and field.control_type == "checkbox" and not isinstance(value, bool):
                if reason == "exact-context user-approved answer" and choices:
                    selected = (value,) if isinstance(value, str) else tuple(value)
                    value = field.label in selected or field.option_value in selected
                else:
                    value, state, reason = None, "needs_review", "checkbox requires an explicit boolean or group selection"
            # Options that load only when opened: plan only values that are
            # themselves options (education entries, a country, a Yes/No fact);
            # the engine commits one exact observed match. A calling code is
            # chosen from real options only, never planned blind.
            lazy_option_value = bool(education_semantics) or slot == "contact.country" \
                or (rule.slot.startswith("screening.") and str(value).strip() in {"Yes", "No"})
            # An unknown work-place choice needs an applicant answer before
            # option discovery; opening its picker cannot establish that fact.
            if (field.control_type == "custom-dropdown" and not field.options and (state != "ready" or not lazy_option_value)
                    and not (state == "needs_review" and work_location_intent(question))):
                value, state, reason = None, "needs_review", "async_options"
            elif field.control_type == "custom-dropdown" and field.options and education_semantics and state == "ready":
                offered = one_offered(value, field.options)
                value, state, reason = (offered, state, reason) if offered else (
                    None, "needs_review", "profile value does not exactly match one offered option")
            # A supported multi-select decision is all-or-nothing and takes
            # precedence over per-control classification and saved answers.
            group_answer = group_answers.get(field.field_id)
            if group_answer is not None and state != "held_for_approval" and not legal_match:
                if group_answer.ready:
                    value, state, reason = group_answer.values[field.field_id], "ready", group_answer.reason
                elif state != "ready":
                    value, state, reason = None, "needs_review", group_answer.reason
            if state != "held_for_approval" and not legal_match and not job_specific_submission:
                from applypilot.answers.employer_relationships import (
                    standing_employer_relationship_choice, standing_international_rotation_choice,
                )

                observed_choices = choices
                if field.control_type == "radio" and field.group_id:
                    observed_choices = tuple(peer.label for peer in fields
                                             if peer.frame_index == field.frame_index and peer.group_id == field.group_id
                                             and peer.control_type == "radio")

                def standing_value(key: str):
                    return None if _review_pending(profile, "standing." + key) else getattr(profile.standing, key)

                relationship_question = field.section_heading if grouped and field.section_heading else field.label or question
                relationship = standing_employer_relationship_choice(
                    relationship_question, employer=job.employer, options=observed_choices, control_type=field.control_type,
                    prior_employment=standing_value("employer_prior_employment"),
                    family_affiliation=standing_value("employer_family_affiliation"),
                )
                rotation = standing_international_rotation_choice(
                    relationship_question, options=observed_choices, control_type=field.control_type,
                    international_rotation=standing_value("employer_international_rotation"),
                )
                explicit_choice = relationship if relationship is not None else rotation
                if explicit_choice is not None:
                    confidence = 1.0
                    slot = "standing.employer_relationship" if relationship is not None else "standing.employer_international_rotation"
                    reason = "explicit standing employer relationship answer" if relationship is not None else "explicit standing international rotation answer"
                    if field.control_type == "radio":
                        value = explicit_choice == field.label
                        state = "ready" if value else "skipped"
                    else:
                        value, state = explicit_choice, "ready"
                    paths = ("employer_prior_employment", "employer_family_affiliation") if relationship is not None else ("employer_international_rotation",)
                    source_fact_ids = tuple("standing." + path for path in paths if standing_value(path) is not None)
            if state != "held_for_approval" and not legal_match and not group_consent_hold and not job_specific_submission:
                from applypilot.decide.forms.status_choices import (
                    _CITIZEN_OPTIONS, _SPONSOR_OPTIONS, _complete, resolve_status_choice,
                )

                native_question = field.section_heading if field.control_type == "radio" and field.section_heading else field.label
                status_options = _status_choices(field, fields)
                explicit_status = resolve_status_choice(
                    native_question, status_options, profile_data, control_type=field.control_type,
                )
                if explicit_status is not None:
                    expected = {"screening.citizenships": _CITIZEN_OPTIONS, "screening.sponsorship": _SPONSOR_OPTIONS,
                                "screening.education_eligibility": ("Yes", "No")}[explicit_status.slot]
                    approved = (explicit_status.value is None and approved_native_choice in status_options
                                and tuple(choices) == status_options and _complete(status_options, expected) is not None
                                and ((state == "ready" and reason == "exact-context user-approved answer")
                                     or (field.control_type == "radio" and state == "skipped"
                                         and reason == "another radio option is selected by the confirmed answer")))
                    selected = approved_native_choice if approved else explicit_status.value
                    slot, confidence = explicit_status.slot, 1.0
                    source_fact_ids = () if approved else explicit_status.source_fact_ids
                    value, state = None, "needs_review"
                    reason = "exact-context user-approved answer" if approved else explicit_status.reason
                    if selected is not None:
                        value = selected == field.label if field.control_type == "radio" else selected
                        state = "ready" if value is not False else "skipped"
            # Deliverables are job-specific narrative work, not profile links.
            # Keep them in review even if broad link classification matched.
            if job_specific_submission:
                value, state, reason = None, "needs_review", "job-specific submission requires an explicit answer"
            if dependent_country and state != "held_for_approval":
                slot, confidence = screening_answer.slot, screening_answer.confidence
                verified = (field.control_type == "button-choice" and selected_country is not None
                            and screening_answer.state == "filled" and not legal_match and not job_specific_submission)
                state, value = ("ready", screening_answer.value) if verified else ("needs_review", None)
                reason = screening_answer.reason if verified else "selected work country needs verified native selection"
                source_fact_ids = ("work_authorization.authorized", "work_authorization.countries") if verified else ()
            category = _field_category(slot, reviewed_text, field.control_type)
            question_key = field.stable_key or field.field_id
            exact_keys = {field.field_id, question_key, answer_binding}
            if category in self.settings.excluded_categories or exact_keys.intersection(self.settings.excluded_fields):
                value, state, reason = None, "skipped", "excluded_by_settings"
                holds = [hold for hold in holds if hold.field_id != field.field_id]
            if self.settings.skip_optional_fields and not (field.required or field.group_required):
                value, state, reason = None, "skipped", "optional_field_skipped"
                holds = [hold for hold in holds if hold.field_id != field.field_id]
            results.append(FieldProposal(
                field.field_id, question, field.selector, field.frame_url, slot, state, reason,
                field.required, value if state == "ready" else None, confidence, choices,
                control_type=field.control_type, group_id=field.group_id,
                group_required=field.group_required, answer_context_key=answer_binding,
                context_text=field.nearby_text, option_label=field.label,
                option_value=field.option_value, source_fact_ids=source_fact_ids,
            ))
        if standing_attestations:
            excluded = {proposal.field_id for proposal in results
                        if proposal.reason in {"excluded_by_settings", "optional_field_skipped"}}
            standing_attestations = {key: hold for key, hold in standing_attestations.items() if key not in excluded}
            # Strict mode retains final attestation review. An explicit
            # autonomous policy can reuse confirmed standing consent below.
            results = [_hold_certification(proposal) if proposal.field_id in standing_attestations else proposal
                       for proposal in results]
            holds.extend(standing_attestations.values())
        plan = FormPlan(job, tuple(results), recipe.name if recipe else None, digest(profile_data), source_fact_digest, document_bindings, holds=tuple(holds))
        if self.settings.automatic_grounded_narratives:
            from applypilot.answers.grounded import grounded_narrative, grounded_profile_digest

            by_id = {field.field_id: field for field in fields}
            drafted = []
            for proposal in plan.fields:
                answer = (grounded_narrative(by_id[proposal.field_id], profile, job)
                          if proposal.state == "needs_review"
                          and proposal.reason == "narrative or third-party context requires an explicit answer"
                          and not requests_code_sample(proposal.label) else None)
                drafted.append(replace(proposal, state="ready", value=answer.value,
                                       reason="automatic narrative from confirmed source statements",
                                       source_fact_ids=answer.sources_used) if answer else proposal)
            plan = replace(plan, fields=tuple(drafted), narrative_fact_digest=grounded_profile_digest(profile))
        if response_policy.enabled:
            return self._autonomous_plan(plan, fields, original_profile, response_policy, standing_attestations,
                                         _conditional_parents or {})
        return self.assisted.upgrade(plan, profile) if self.assisted is not None else plan

    def _fill_plan_passes(self) -> tuple[dict[str, Any], ...]:
        return ({},)

    def run(
        self, page: Any, profile: ProfileV2, job: JobContext, *,
        settings: AutofillSettings | None = None,
        approval: Mapping[str, Any] | Callable[[FormPlan], Mapping[str, Any] | None] | None = None,
        accounts: Any | None = None,
        documents: Iterable[DocumentVariant] = (),
        write_only: Collection[tuple[int, str]] | None = None,
        account_approval: Mapping[str, Any] | None = None,
        source_binding: Any = None,
        account_deadline: float | None = None,
    ) -> dict[str, Any]:
        """Re-plan newly revealed controls and each explicitly enabled next page.

        ``approval`` is an exact-plan approval record, or a function that returns
        the record for the plan being executed (its digest binding still
        applies). ``write_only`` limits writes to these (frame, stable key)
        identities, so an approval pass touches only the approved fields.
        ``account_approval`` authorizes only an account step; without it a
        mapping ``approval`` serves both.
        """
        from applypilot.autofill import FieldAction, FieldStatus
        from applypilot.autofill.navigation import ApplicationNavigation
        options = settings or AutofillSettings()
        plan_passes = self._fill_plan_passes() if approval is None and write_only is None else ({},)
        if source_binding is None:
            source_binding = job.source_binding
        navigation = ApplicationNavigation(page, job.url, source_binding=source_binding)
        if not job.location:
            # Job-country questions need the posting's own location.
            located = page_job_location(page)
            if located:
                job = replace(job, location=located)
        document_variants = tuple(documents)
        engine = AutofillEngine(page, options)
        embed_deadline = (time.monotonic() + _EMBEDDED_STARTUP_TIMEOUT_SECONDS
                          if navigation.greenhouse_posting else None)
        actions = []
        # Immutable write claims retain measurement evidence. Only the current
        # final audits establish verified readiness after later mutations.
        filled_claims = []
        audits = _ConvergedAudits()
        page_plans = []
        blocked = None
        gate = None
        visited_tabs: set[str] = set()  # in-page tabs opened on the current step
        done_on_step: set[tuple[int, str]] = set()  # verified on this step, so a later tab pass skips them
        account_attempts: dict[str, int] = {}
        application_state = "unknown"
        for page_number in range(options.max_pages):
            attempted = set()
            review_after_attempt: dict[str, str] = {}
            claims = []
            choice_proofs: dict[str, tuple[VerifiedChoice, FieldProposal]] = {}
            retained_choices: dict[str, FieldProposal] = {}
            conditional_proofs: dict[str, ConditionalExplanation | None] = {}
            written_conditionals: dict[str, ConditionalExplanation] = {}
            country_proofs: dict[str, tuple[CountryAuthorization, FieldProposal]] = {}
            pending_uploads: dict[str, tuple[FieldState, Any, FieldProposal]] = {}
            plan = None
            entered_step = False
            history_prepared = False
            for _ in range(500):
                fields = engine.discover()
                if any("native_upload_controls_unavailable" in error for error in engine.discovery_errors):
                    blocked = "upload_discovery_requires_review"
                    break
                gate = detect_account_gate(page, fields)
                application_state = navigation.surface(fields, account_gate=gate, allow_submit_only=True)
                scope_problem = navigation.check(fields, allow_auth=gate is not None and accounts is not None)
                if scope_problem:
                    blocked = scope_problem
                    if (scope_problem == "application_frame_scope_changed_requires_review"
                            and embedded_application_scope(fields) == frozenset()):
                        # Preserve the observed, held controls for review. Do
                        # not enumerate menus, expand history, or write into
                        # either competing application surface.
                        plan = _held_observed_plan(fields, profile, job, "ambiguous_application_surfaces")
                        blocked = "ambiguous_application_surfaces"
                    break
                if embed_deadline is not None and page_number == 0 and not entered_step:
                    # The host load can precede creation of the application frame.
                    scope = embedded_application_scope(fields)
                    if scope == frozenset():
                        blocked = "ambiguous_application_surfaces"
                    elif scope is None:
                        gates = engine.discovery_gates
                        if not gates and gate is None and time.monotonic() < embed_deadline:
                            page.wait_for_timeout(150)
                            continue
                        blocked = gates[0] if gates else "no_application_fields_observed"
                    if blocked:
                        if fields:
                            plan = _held_observed_plan(fields, profile, job, blocked)
                        break
                if gate is not None:
                    account_record = account_approval if account_approval is not None else (
                        approval if isinstance(approval, Mapping) else None)
                    if accounts is not None and account_record is not None and not options.dry_run:
                        key = str(page.url)
                        account_attempts[key] = account_attempts.get(key, 0) + 1
                        if account_attempts[key] > 2:
                            blocked = "account_attempt_limit_requires_review"
                            break
                        extra = {"deadline": account_deadline} if account_deadline is not None else {}
                        account_profile = profile
                        if self.settings.use_application_email and self.settings.application_email.strip():
                            account_profile = profile.model_copy(update={"contact": profile.contact.model_copy(
                                update={"email": self.settings.application_email.strip()})})
                        account_result = accounts.run(page, account_profile, job.url, account_record, **extra)
                        gate["account_status"] = account_result.status
                        if account_result.status in {"signed_in", "account_created", "verified"}:
                            gate = None
                            blocked = navigation.resume_after_auth(timeout_ms=options.page_change_timeout_ms)
                            if blocked:
                                break
                            engine = AutofillEngine(page, options)
                            entered_step = False
                            history_prepared = False
                            attempted.clear()
                            done_on_step.clear()
                            visited_tabs.clear()
                            continue
                    break
                if not fields:
                    if application_state == "review" and page_plans:
                        # A real Next can end on a read-only review. Keep the
                        # audited previous steps without inventing new fields.
                        break
                    if (not page_plans and application_state in {'overview', 'unknown'}
                            and not getattr(engine, 'discovery_gates', ())):
                        try:
                            opened, problem = navigation.open_entry(engine)
                        except Exception:
                            blocked = 'application_entry_navigation_failed'
                            break
                        if problem:
                            blocked = problem
                            break
                        if opened:
                            continue
                    if application_state in {"confirmation", "account_home", "overview"}:
                        blocked = f"application_{application_state}_requires_review"
                        break
                    # A frame an adapter held (a visible CAPTCHA, a sign-in
                    # page) is the reason, not an empty form.
                    gates = getattr(engine, "discovery_gates", None) or []
                    blocked = gates[0] if gates else "no_application_fields_observed"
                    break
                if all(field.control_type == "search" or re.fullmatch(
                        r"(?:search(?: jobs)?|keywords?|job search)", field.label.strip(), re.IGNORECASE)
                       for field in fields):
                    blocked = "no_application_fields_observed"
                    plan = _held_observed_plan(fields, profile, job, blocked)
                    break
                if not history_prepared:
                    from applypilot.autofill.history import expand_history_rows

                    blocked = expand_history_rows(engine, profile)
                    if blocked:
                        break
                    history_prepared = True
                    fields = engine.discover()
                fields = engine.enumerate_options(fields)
                if not entered_step:
                    blocked = navigation.enter_step(fields)
                    if blocked:
                        break
                    entered_step = True
                if any(re.search(r"not a bot auto-applying|figure out the correct secret", field.label, re.I) for field in fields):
                    blocked = "applicant_challenge_requires_user_action"
                    break
                parents = {}
                if not options.dry_run:
                    followups = [f for f in fields if f.required and f.control_type in {"text", "textarea"}
                                 and yes_followup_parent_count(f.label) is not None]
                    if followups and self._response_policy().enabled:
                        for child in followups:
                            if child.field_id not in conditional_proofs:
                                conditional_proofs[child.field_id] = ConditionalExplanation.observe(
                                    engine, child, fields, attempted | done_on_step,
                                )
                            proof = conditional_proofs[child.field_id]
                            if (proof is not None and all(parent.control_type != "custom-dropdown"
                                                         or parent.field_id in choice_proofs for parent in proof.parents)
                                    and (ids := proof.verified_parent_ids(engine, child, claims))):
                                parents[child.field_id] = ids
                conditional_context = {"_conditional_parents": parents} if parents else {}
                selected_countries = {}
                for field in fields:
                    if (binding := country_proofs.get(field.field_id)) is not None:
                        proof, approved = binding
                        if self._country_approval_current(proof, approved) and proof.current(engine, field):
                            selected_countries[field.field_id] = proof.country
                if selected_countries:
                    conditional_context["_selected_countries"] = selected_countries
                for plan_options in plan_passes:
                    plan = self.plan(fields, profile, job, documents=document_variants,
                                     **conditional_context, **plan_options)
                    ready = {f.field_id: f.value for f in plan.fields if f.state == "ready"}
                    if approval is not None and not options.dry_run:
                        record = approval(plan) if callable(approval) else approval
                        if record is not None:
                            ready.update(plan.approved_hold_values(record))
                    if write_only is not None:
                        identity = {f.field_id: (f.frame_index, f.stable_key or f.field_id) for f in fields}
                        ready = {key: value for key, value in ready.items() if identity.get(key) in write_only}
                    # A sanctions follow-up ("Not applicable…") is written only after its
                    # parent's "None of the above" was committed and read back.
                    follow_ups = {f.field_id for f in plan.fields if f.reason == SANCTIONS_FOLLOW_UP_REASON}
                    sanctions_parents = {f.field_id for f in plan.fields
                                         if f.reason == SANCTIONS_PARENT_REASON and f.value is True}
                    if follow_ups and not sanctions_parents & {claimed.field_id for claimed, _value in claims}:
                        ready = {key: value for key, value in ready.items() if key not in follow_ups}
                    field = next((f for f in fields if f.field_id in ready
                                  and (f.frame_index, f.stable_key or f.field_id) not in attempted
                                  and (f.frame_index, f.stable_key or f.field_id) not in done_on_step), None)
                    if field is not None:
                        break
                if field is None:
                    break
                attempted.add((field.frame_index, field.stable_key or field.field_id))
                value = ready[field.field_id]
                if options.dry_run:
                    actions.append(FieldAction(field, FieldStatus.SKIPPED, "dry_run_would_fill", expected=value, dry_run=True))
                elif value is False and field.control_type == "checkbox" and not (field.required or field.group_required) \
                        and _already_unticked(engine, field):
                    # G6: declining an optional opt-in that is already unticked needs no write (rules 1.7, 2.5);
                    # a pre-ticked box is still unticked.
                    continue
                else:
                    original_proposal = next(item for item in plan.fields if item.field_id == field.field_id)
                    country_parent = None
                    if (original_proposal.reason == "exact-context user-approved answer"
                            and isinstance(value, str) and selected_country_code(value) is not None
                            and (dependent := _country_followup(fields, field)) is not None):
                        child, intermediate = dependent
                        country_parent = CountryAuthorization.observe(engine, field, child, intermediate, value)
                    country_binding = country_proofs.get(field.field_id)
                    guarded_country = (references_selected_country(field.label)
                                       or references_selected_country(field.section_heading))
                    choice_proof = None
                    conditional_parent = (isinstance(value, str) and value.casefold() == "no"
                                          and any(proof is not None and field in proof.parents
                                                  for proof in conditional_proofs.values()))
                    guarded_choice = VerifiedChoice.requires_proof(field, value) and (
                        original_proposal.reason == "exact-context user-approved answer" or conditional_parent
                    )
                    if guarded_choice:
                        choice_proof = VerifiedChoice.observe(engine, field, value)
                    guarded_conditional = (field.control_type in {"text", "textarea"}
                                           and yes_followup_parent_count(field.label) is not None)
                    conditional = conditional_proofs.get(field.field_id) if original_proposal.conditional_parent_ids else None
                    if guarded_choice and choice_proof is None:
                        action = FieldAction(field, FieldStatus.NEEDS_REVIEW, "approved_choice_native_widget_unproven", value)
                    elif guarded_country:
                        if (country_binding is None
                                or selected_countries.get(field.field_id) != country_binding[0].country
                                or original_proposal.state != "ready" or original_proposal.value != value
                                or not self._country_approval_current(*country_binding)):
                            action = FieldAction(field, FieldStatus.NEEDS_REVIEW, "selected_work_country_not_verified", value)
                        else:
                            action = engine._write(field, value, country_authorization=country_binding[0])
                    elif guarded_conditional or original_proposal.conditional_parent_ids:
                        if (conditional is None or not original_proposal.conditional_parent_ids
                                or parents.get(field.field_id) != original_proposal.conditional_parent_ids):
                            action = FieldAction(field, FieldStatus.NEEDS_REVIEW, "conditional_parent_proof_missing", value)
                        else:
                            action = engine._write(field, value, conditional=conditional)
                            if action.status == FieldStatus.FILLED:
                                if conditional.current(engine, field, expected=value):
                                    written_conditionals[field.field_id] = conditional
                                else:
                                    action = FieldAction(field, FieldStatus.FAILED,
                                                         "conditional_parents_changed_after_write", value)
                    elif choice_proof is not None:
                        action = engine._write(field, value, choice=choice_proof)
                    else:
                        action = engine._write(field, value)
                    actions.append(action)
                    if choice_proof is not None:
                        if action.status == FieldStatus.FILLED:
                            choice_proofs[field.field_id] = (choice_proof, original_proposal)
                        else:
                            choice_proof.close()
                    if country_parent is not None:
                        if action.status == FieldStatus.FILLED and country_parent.current(engine, country_parent.child):
                            country_proofs[country_parent.child.field_id] = (country_parent, original_proposal)
                        else:
                            country_parent.close()
                    if (guarded_choice or guarded_country or guarded_conditional
                            or original_proposal.conditional_parent_ids) and action.status != FieldStatus.FILLED:
                        review_after_attempt[field.field_id] = action.reason
                        blocked = "write_verification_requires_review"
                        break
                    if action.status == FieldStatus.SKIPPED:
                        continue
                    if action.status == FieldStatus.NEEDS_REVIEW:
                        if field.field_id in audits.current:
                            audits.add(engine, action)
                        review_after_attempt[field.field_id] = action.reason
                        if field.control_type == "file":
                            proposal = next(item for item in plan.fields if item.field_id == field.field_id)
                            pending_uploads[field.field_id] = (field, value, proposal)
                        continue
                    if action.status != FieldStatus.FILLED:
                        if field.field_id in audits.current:
                            audits.add(engine, action)
                        review_after_attempt[field.field_id] = action.reason
                        if field.control_type == "file":
                            proposal = next(item for item in plan.fields if item.field_id == field.field_id)
                            pending_uploads[field.field_id] = (field, value, proposal)
                        # A rejected value is local to that field.  A detached
                        # or navigated browsing context invalidates every
                        # discovered control and remains a page-level hazard.
                        try:
                            engine._frame(field)
                        except Exception:
                            blocked = "write_verification_requires_review"
                            break
                        continue
                    claims.append((field, value))
                    filled_claims.append(asdict(action))
            else:
                blocked = "dynamic_field_limit_requires_review"
            audit_candidates = list(claims)
            claimed_ids = {field.field_id for field, _value in claims}
            audit_candidates.extend((old, expected) for identifier, (old, expected, _proposal) in pending_uploads.items()
                                    if identifier not in claimed_ids and review_after_attempt.get(identifier) != "file_upload_requires_explicit_job_permission")
            if not options.dry_run and audit_candidates:
                current_fields = engine.discover()
                current_by_key = {(item.frame_index, item.stable_key or item.field_id): item for item in current_fields}
                for old, expected in audit_candidates:
                    current = current_by_key.get((old.frame_index, old.stable_key or old.field_id))
                    if current is None:
                        audit = FieldAction(old, FieldStatus.FAILED, "control_unavailable_after_other_writes", expected)
                    elif not engine.same_context(old, current):
                        audit = FieldAction(old, FieldStatus.FAILED, "control_context_changed_after_other_writes", expected)
                    elif _audit_semantics(old) != _audit_semantics(current):
                        audit = FieldAction(current, FieldStatus.FAILED, "control_semantics_changed_after_other_writes", expected)
                    else:
                        audit = engine.verify(current, expected)
                        country_binding = country_proofs.get(old.field_id)
                        if audit.status == FieldStatus.FILLED and country_binding is not None:
                            proof, approved = country_binding
                            if not proof.current(engine, current) or not self._country_approval_current(proof, approved):
                                audit = FieldAction(current, FieldStatus.FAILED,
                                                    "selected_work_country_changed_after_write", expected)
                        if audit.status == FieldStatus.FILLED:
                            for proof, approved in country_proofs.values():
                                if (proof.parent.field_id == old.field_id and self._country_approval_current(proof, approved)
                                        and proof.current(engine, proof.child)):
                                    retained_choices[old.field_id] = approved
                        dependency = written_conditionals.get(old.field_id)
                        if (audit.status == FieldStatus.FILLED and dependency is not None
                                and not dependency.current(engine, current, expected=expected)):
                            audit = FieldAction(current, FieldStatus.FAILED,
                                                "conditional_parents_changed_after_write", expected)
                        retained = choice_proofs.get(old.field_id)
                        if audit.status == FieldStatus.FILLED and retained is not None:
                            proof, approved = retained
                            is_approved = approved.reason == "exact-context user-approved answer"
                            saved = self.answer_bank.lookup(approved.field_id, approved.label,
                                                            context_key=approved.answer_context_key,
                                                            choices=approved.options) if is_approved else None
                            if not proof.current(engine, current) or (is_approved and (saved is None or saved.value != expected)):
                                audit = FieldAction(current, FieldStatus.FAILED,
                                                    "verified_choice_context_changed_after_write", expected)
                            elif is_approved and not current.nearby_text.strip():
                                retained_choices[old.field_id] = approved
                        if audit.status == FieldStatus.FILLED:
                            done_on_step.add((old.frame_index, old.stable_key or old.field_id))
                            if old.field_id in pending_uploads:
                                pending_uploads.pop(old.field_id)
                                review_after_attempt.pop(old.field_id, None)
                                actions.append(audit)
                                filled_claims.append(asdict(audit))
                    audit = audits.add(engine, audit)
                    if audit.status != FieldStatus.FILLED:
                        if old.field_id in choice_proofs or old.field_id in written_conditionals or old.field_id in country_proofs:
                            retained_choices.pop(old.field_id, None)
                            review_after_attempt[old.field_id] = audit.reason
                        actions.append(audit)
                        blocked = blocked or "write_verification_requires_review"
            for proof, _approved in choice_proofs.values():
                proof.close()
            for proof in conditional_proofs.values():
                if proof is not None:
                    proof.close()
            for proof, _approved in country_proofs.values():
                proof.close()
            if plan is not None:
                current = {proposal.field_id: proposal for proposal in plan.fields}
                for identifier, approved in retained_choices.items():
                    proposal = current.get(identifier)
                    if (proposal is not None and proposal.state == "needs_review"
                            and proposal.label == approved.label and proposal.options in {(), approved.options}
                            and (proposal.reason == "work-country intent requires an exact-job answer"
                                 or (not proposal.context_text.strip()
                                     and proposal.reason in {"no confirmed profile mapping", "async_options"}))):
                        current[identifier] = approved
                for identifier, (_old, _expected, proposal) in pending_uploads.items():
                    # Preserve real, observed upload failures even when the
                    # provider removes its input from subsequent discovery.
                    if identifier in current and current[identifier].control_type != "file":
                        identifier += ":unresolved-upload:" + digest(proposal.answer_context_key)[:10]
                    current[identifier] = replace(proposal, field_id=identifier, state="needs_review", value=None,
                                                  reason=review_after_attempt.get(proposal.field_id, "upload_verification_requires_review"))
                plan = replace(plan, fields=tuple(
                    replace(proposal, state="needs_review", reason=review_after_attempt[proposal.field_id], value=None,
                            conditional_parent_ids=(), autonomous_response=(
                                None if proposal.conditional_parent_ids else proposal.autonomous_response))
                    if proposal.field_id in review_after_attempt else proposal for proposal in current.values()
                ))
                page_plans.append(plan)
            if blocked or gate or (application_state == "review" and plan is None):
                break
            if not options.fill_all_pages or not options.auto_continue or options.dry_run:
                break
            if plan.to_dict()["required_unresolved"]:
                blocked = "required_fields_need_review"
                break
            if page_number + 1 == options.max_pages:
                blocked = "page_limit_requires_review"
                break
            # Every in-page tab's panel is filled before the step's Next: each tab is a pass of its own.
            if engine._open_next_tab(visited_tabs):
                continue
            validated = audits.validate_step()
            if validated is None:
                blocked = "write_verification_requires_review"
                break
            if navigation.match and navigation.match.publication_id and plan is not None:
                from applypilot.autopilot.submission_context import remember_oneclick_step

                verified = {audit.field.field_id for audit in audits.finish() if id(audit) in validated}
                remember_oneclick_step(page, [field for field in plan.to_dict()['fields']
                                              if field['state'] == 'ready' and field['field_id'] in verified])
            advanced, problem = navigation.advance(engine)
            visited_tabs.clear()
            done_on_step.clear()
            if problem or not advanced:
                blocked = problem
                break
            audits.retire_step(validated)
        final_audits = audits.finish()
        output = {"actions": [asdict(action) for action in actions], "filled_claims": filled_claims,
                  "final_audits": [asdict(audit) for audit in final_audits],
                  "audit_history": [asdict(audit) for audit in audits.history], "submission_authorized": False,
                  "discovery_errors": engine.discovery_errors, "page_plans": [p.to_dict() for p in page_plans],
                  "application_state": application_state}
        if page_plans:
            combined = {f.field_id: f for p in page_plans for f in p.fields}
            for identifier in audits.conflicts:
                originals = [field for plan in page_plans for field in plan.fields if field.field_id == identifier]
                if originals:
                    combined[identifier] = replace(originals[0], state="needs_review", value=None,
                                                   required=any(field.required for field in originals),
                                                   reason="control_context_changed_across_steps")
            if audits.conflicts:
                blocked = blocked or "write_verification_requires_review"
            output["plan"] = replace(page_plans[-1], fields=tuple(combined.values())).to_dict()
        if blocked:
            output["blocked"] = blocked
        if gate:
            output.update(gate)
            output["blocked"] = ("captcha_skipped" if gate.get("account_status") == "captcha_skipped"
                                 else "account_gate_requires_specific_job_review")
        return output

    @staticmethod
    def suggest(
        plan: FormPlan, service: AnswerService, profile: ProfileV2 | None = None, *,
        best_effort_ai_answers: bool = False,
        approval_binding: Mapping[str, Any] | None = None,
        dry_run: bool = True,
    ) -> FormPlan:
        """Attach review-only proposals, with a narrowly approval-bound choice opt-in."""
        narrative = {
            field.field_id: build_narrative_draft(
                question=field.label, field_id=field.field_id,
                job_context_key=field.answer_context_key, profile=profile,
                employer=plan.job.employer, title=plan.job.title,
                description=plan.job.description,
            ).to_dict()
            for field in plan.fields
            if profile is not None
            and field.state == "needs_review"
            and field.reason == "narrative or third-party context requires an explicit answer"
            and not is_structured_choice_control(field.control_type)
            and not is_optional_additional_information(field.label, required=field.required)
        }
        candidates = [field for field in plan.fields if field.state == "needs_review"
            and field.field_id not in narrative
            and not _LEGAL.search(field.label)
            and not is_optional_additional_information(field.label, required=field.required)]
        ai_questions = [UnresolvedQuestion(
            field.field_id, field.label, field.options,
            section=field.label.split(":", 1)[0] if ":" in field.label else "",
            form_context=field.context_text,
        ) for field in candidates]
        llm_client = service._llm_client
        if ai_questions and llm_client is None:
            from applypilot.llm import get_client
            try:
                llm_client = get_client()
            except RuntimeError:
                # No model configured: the offline narrative drafts and the consent holds still stand.
                ai_questions = []
        ai_answers = suggest_answers(
            ai_questions, employer=plan.job.employer, title=plan.job.title,
            description=plan.job.description, llm_client=llm_client,
        ) if ai_questions else []
        proposed: dict[str, Any] = {answer.question_id: answer.to_dict() for answer in ai_answers}
        proposed.update(narrative)
        # Best effort is intentionally restricted to non-sensitive choices in a
        # live run whose exact job URL is present in the caller's approval.
        approved_job = bool(
            approval_binding and approval_binding.get("approved") is True
            and canonicalize_url(str(approval_binding.get("job_url", ""))) == canonicalize_url(plan.job.url)
        )
        values = {answer.question_id: answer.value for answer in ai_answers}
        def attach(field: FieldProposal) -> FieldProposal:
            suggestion = proposed.get(field.field_id)
            if (best_effort_ai_answers and approved_job and not dry_run and field.options
                    and field.field_id in values):
                return replace(field, state="ready", value=values[field.field_id],
                               reason="best-effort AI choice under exact-job approval",
                               suggested_value=suggestion)
            return replace(field, suggested_value=suggestion)
        attached = tuple(attach(field) for field in plan.fields)
        if any(field.reason == "best-effort AI choice under exact-job approval" and field.state == "ready" for field in attached):
            # A guessed answer means the certification can no longer be honest.
            attached = tuple(_hold_certification(field) if field.reason == _STANDING_ATTESTATION else field
                             for field in attached)
        return replace(plan, fields=attached)

    @staticmethod
    def track(plan: FormPlan, tracker: ApplicationTracker) -> str:
        answers = []
        for field in plan.fields:
            # A response may be ready for this application without becoming a
            # confirmed fact in the tracker. Its value and provenance stay in
            # the plan and approval packet.
            confirmed = field.state == "ready" and field.autonomous_response is None
            answers.append(CapturedAnswer(
                field.label.strip() or f"Unlabeled {field.control_type or 'form'} field ({field.field_id})",
                str(field.value) if confirmed else None,
                confirmed=confirmed, needs_review=not confirmed,
            ))
        return tracker.record(ApplicationRecord(
            employer=plan.job.employer, role=plan.job.title, requisition_id=plan.job.requisition_id,
            canonical_url=plan.job.url, questions=tuple(answers),
            field_states=tuple(TrackedField(f.field_id, "needs_review" if f.state == "needs_review" else "skipped", "planned: " + f.reason) for f in plan.fields),
        ))


def ranked_profile_skills(profile: ProfileV2, job_description: str) -> list[str]:
    """Rank only skill names the applicant supplied, retaining original wording."""
    labels = [skill.name for index, skill in enumerate(profile.skills) if not _review_pending(profile, f"skills.{index}")]
    return _rank_labels(job_description, labels)


def _rank_labels(context: str, labels: Iterable[str]) -> list[str]:
    remaining = list(dict.fromkeys(labels))
    ranked: list[str] = []
    while remaining:
        result = decide("evidence", context, remaining)
        ranked.append(result["label"])
        remaining.remove(result["label"])
    return ranked


def write_private_json(path: Path, value: Any) -> None:
    """Atomically store applicant-owned values outside source control."""
    import os
    import tempfile
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix=".copilot-")
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2, default=str)
            stream.write("\n")
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def checked_plan(path: Path, *, official_url: str, fact_digest: str) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    claimed = value.pop("sha256", None)
    if claimed != digest(value) or value.get("schema_version") != "applypilot.copilot-plan.v1":
        raise ValueError("form plan digest or schema is invalid")
    if canonicalize_url(value["job"]["url"]) != canonicalize_url(official_url):
        raise ValueError("form plan belongs to another job")
    if value.get("source_fact_digest") != fact_digest:
        raise ValueError("form plan facts changed; regenerate the plan")
    if value.get("required_unresolved"):
        raise ValueError("required form answers still need review")
    for document in value.get("documents", {}).values():
        path = Path(document["path"])
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != document["sha256"]:
            raise ValueError("reviewed document changed; regenerate the plan")
    binding = value.get("application_binding") or {}
    if binding:
        verified = reviewed_navigation(official_url, binding["application_url"], binding["application_url"], Path(binding["evidence_path"]))
        if verified != binding:
            raise ValueError("reviewed application navigation changed; regenerate the plan")
    value["sha256"] = claimed
    return value
