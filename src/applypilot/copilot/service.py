# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local form planning shared by visible-browser handoffs and offline replays."""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass, replace, field as dataclass_field
from pathlib import Path
from typing import Any, Iterable, Mapping
from urllib.parse import urlsplit

from applypilot.answers import AnswerBank, AnswerService, Question, QuestionKind
from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.decide import decide
from applypilot.decide.forms import FieldClassifier, FieldControl, answer_screening_question, rules_baseline
from applypilot.profile_v2 import ProfileV2, DocumentVariant, JobDocumentContext, migrate_legacy_profile, select_documents
from applypilot.recipes import match_recipe
from applypilot.tracker import ApplicationRecord, ApplicationTracker, CapturedAnswer
from applypilot.tracker import FieldState as TrackedField
from applypilot.tracker.store import canonicalize_url


@dataclass(frozen=True)
class JobContext:
    url: str
    employer: str
    title: str
    requisition_id: str = ""
    description: str = ""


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


@dataclass(frozen=True)
class FormPlan:
    job: JobContext
    fields: tuple[FieldProposal, ...]
    recipe: str | None
    profile_digest: str
    source_fact_digest: str = ""
    documents: dict[str, Any] = dataclass_field(default_factory=dict)
    schema_version: str = "applypilot.copilot-plan.v1"

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["counts"] = {state: sum(f.state == state for f in self.fields) for state in ("ready", "needs_review", "skipped")}
        unresolved = {f.field_id for f in self.fields if f.required and (
            f.state != "ready" or (f.control_type in {"checkbox", "radio"} and f.value is not True)
        )}
        groups = {f.group_id for f in self.fields if f.group_id and f.group_required}
        for group in groups:
            members = [f for f in self.fields if f.group_id == group]
            if not any(f.state == "ready" and f.value is True for f in members):
                unresolved.add(members[0].field_id)
        data["required_unresolved"] = sorted(unresolved)
        data["submission_authorized"] = False
        data["sha256"] = digest(data)
        return data


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode()).hexdigest()


def load_profile(value: Mapping[str, Any]) -> ProfileV2:
    return ProfileV2.model_validate(value) if "schema_version" in value else migrate_legacy_profile(dict(value))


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
    return digest([canonicalize_url(job_url), frame_surface, field.frame_index, identity, field.section_heading])


def _review_pending(profile: ProfileV2, path: str) -> bool:
    return any(path == p or path.startswith(p + ".") or p.startswith(path + ".") for p in profile.review_required)


def _profile_value(profile: ProfileV2, slot: str) -> Any:
    if _review_pending(profile, slot):
        return None
    if slot.startswith("contact."):
        key = slot.split(".", 1)[1]
        if key in {"city_region", "location"}:
            keys = ("city", "region") if key == "city_region" else ("city", "region", "country")
            if all(not _review_pending(profile, "contact." + item) and getattr(profile.contact, item) for item in keys):
                return ", ".join(getattr(profile.contact, item) for item in keys)
            return None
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
        if label == "website" and not links:
            links = [str(link.url) for link in profile.links if link.label.casefold() in {"portfolio", "website"}]
        return links[0] if len(links) == 1 else None
    if slot in {"education.school", "education.degree"} and len(profile.education) == 1:
        return getattr(profile.education[0], "institution" if slot.endswith("school") else "degree")
    if slot in {"employment.company", "employment.title"}:
        current = [item for item in profile.experience if item.current is True]
        if len(current) == 1:
            return getattr(current[0], "organization" if slot.endswith("company") else "title")
    if slot == "availability.notice_period" and not _review_pending(profile, "start_date.notice_period_days"):
        days = profile.start_date.notice_period_days
        return f"{days} days" if days is not None else None
    return None


_LEGAL = re.compile(r"\b(certify|certification|attest|consent|agree|privacy|terms|signature|ssn|social security|password)\b", re.I)
_SENSITIVE = re.compile(r"\b(gender|race|ethnic\w*|hispanic|latin[oa]x?|indigenous|pronouns?|veteran\w*|disabil\w*|citizen\w*|religion|sexual|date of birth|marital|pregnan\w*)\b", re.I)


class FormAssistant:
    """Connect field understanding, profile facts, saved answers, and tracking.

    Plans contain proposals, never a claim that values were written. Only the
    browser engine's read-back results can be called filled. No submission or
    account-creation operation exists in this service.
    """
    def __init__(self, *, answer_bank: AnswerBank | None = None) -> None:
        self.answer_bank = answer_bank or AnswerBank()
        self.classifier = FieldClassifier()

    def plan(
        self, fields: Iterable[FieldState], profile: ProfileV2, job: JobContext,
        *, source_fact_digest: str = "", documents: Iterable[DocumentVariant] = (),
    ) -> FormPlan:
        recipe = match_recipe(job.url)
        fields = list(fields)
        if recipe is None:
            embedded = [match_recipe(field.frame_url) for field in fields]
            matches = {item.name: item for item in embedded if item is not None}
            recipe = next(iter(matches.values())) if len(matches) == 1 else None
        results: list[FieldProposal] = []
        profile_data = profile.model_dump(mode="json")
        variants = list(documents)
        selection = select_documents(
            JobDocumentContext(job_id=job.url, title=job.title), variants,
            decision_model=lambda _job, labels: _rank_labels(job.description or job.title, labels),
        )
        selected = {variant.kind.value: variant for variant in variants if variant.document_id in {selection.resume_id, selection.cover_letter_id}}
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
            value: Any = None
            reason = "no confirmed profile mapping"
            state = "needs_review"
            if _LEGAL.search(question) or _SENSITIVE.search(question):
                reason = "applicant must review this question explicitly"
            elif slot.startswith("screening.") or slot == "education.graduation_date":
                answer = answer_screening_question(control, profile_data, classifier=self.classifier)
                value, reason = answer.value, answer.reason
                state = "ready" if answer.state == "filled" else "needs_review"
            elif (field.control_type == "textarea" and slot != "contact.address") or re.search(r"^(?:please\s+)?(?:tell|describe|explain|why|how|share|let)\b|\b(referral|referred|referrer|previously applied|if different)\b", question, re.I):
                reason = "narrative or third-party context requires an explicit answer"
            elif slot.startswith("documents.") or field.control_type == "file":
                reason = "document upload requires a reviewed job-bound document and explicit permission"
                kind = "cover_letter" if slot == "documents.cover_letter" else "resume" if slot == "documents.resume" else ""
                if field.control_type == "file" and kind in document_bindings:
                    value, state, reason = document_bindings[kind]["path"], "ready", "reviewed job-bound document; upload still requires permission"
            elif rule.slot != "unknown" or model.confidence >= 0.9:
                value = _profile_value(profile, slot)
                if value is not None and str(value).strip() and not str(value).startswith("YOUR_"):
                    state, reason = "ready", "explicit reviewed profile value"
            # Only a human-approved, exact-context answer can resolve these
            # questions. Similarity and generated proposals never can.
            hard_blocked = bool(re.search(r"\b(password|ssn|social security|bank account|credit card)\b", question, re.I))
            if state != "ready" and not hard_blocked:
                saved = self.answer_bank.lookup(
                    field.field_id, question, context_key=answer_binding, choices=choices,
                )
                if saved is not None:
                    value, state, reason = saved.value, "ready", "exact-context user-approved answer"
            if state == "ready" and field.options and field.control_type not in {"radio", "checkbox"}:
                matches = [option for option in field.options if option.strip().casefold() == str(value).strip().casefold()]
                if len(matches) == 1:
                    value = matches[0]
                else:
                    value, state, reason = None, "needs_review", "confirmed value is not one exact offered option"
            if state == "ready" and field.control_type == "radio":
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
            results.append(FieldProposal(
                field.field_id, question, field.selector, field.frame_url, slot, state, reason,
                field.required, value if state == "ready" else None, confidence, choices,
                control_type=field.control_type, group_id=field.group_id,
                group_required=field.group_required, answer_context_key=answer_binding,
            ))
        return FormPlan(job, tuple(results), recipe.name if recipe else None, digest(profile_data), source_fact_digest, document_bindings)

    def run(self, page: Any, profile: ProfileV2, job: JobContext, *, settings: AutofillSettings | None = None) -> dict[str, Any]:
        sign_in = page.get_by_role("heading", name=re.compile(r"^(?:sign in|create (?:an? )?account)$", re.I))
        if page.locator("input[type='password']").count() or any(item.is_visible() for item in sign_in.all()):
            return {"blocked": "account_gate_requires_specific_job_review", "actions": [], "submission_authorized": False}
        engine = AutofillEngine(page, settings or AutofillSettings())
        fields = engine.discover()
        if not fields:
            return {"blocked": "no_application_fields_observed", "actions": [], "submission_authorized": False}
        if any(re.search(r"not a bot auto-applying|figure out the correct secret", field.label, re.I) for field in fields):
            return {"blocked": "applicant_challenge_requires_user_action", "actions": [], "submission_authorized": False}
        plan = self.plan(fields, profile, job)
        values = {field.field_id: field.value for field in plan.fields if field.state == "ready"}
        actions = engine.run(values)
        return {"plan": plan.to_dict(), "actions": [asdict(action) for action in actions], "discovery_errors": engine.discovery_errors}

    @staticmethod
    def suggest(plan: FormPlan, service: AnswerService) -> FormPlan:
        """Explicitly requested suggestions stay in review and are never fill values."""
        questions = [Question(
            field.field_id, field.label,
            QuestionKind.SINGLE_CHOICE if field.options else QuestionKind.TEXT,
            field.options,
            requires_applicant_fact=field.slot != "unknown",
            context_key=field.answer_context_key,
        ) for field in plan.fields if field.state == "needs_review" and not _LEGAL.search(field.label)]
        answers = service.answer(questions, job_description=plan.job.description,
                                 form_context=json.dumps({"url": plan.job.url, "employer": plan.job.employer, "role": plan.job.title}))
        proposed = {answer.question_id: answer.value for answer in answers}
        return replace(plan, fields=tuple(replace(field, suggested_value=proposed.get(field.field_id)) for field in plan.fields))

    @staticmethod
    def track(plan: FormPlan, tracker: ApplicationTracker) -> str:
        answers = tuple(CapturedAnswer(
            field.label, str(field.value) if field.state == "ready" else None,
            confirmed=field.state == "ready", needs_review=field.state != "ready",
        ) for field in plan.fields)
        return tracker.record(ApplicationRecord(
            employer=plan.job.employer, role=plan.job.title, requisition_id=plan.job.requisition_id,
            canonical_url=plan.job.url, questions=answers,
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
    value["sha256"] = claimed
    return value
