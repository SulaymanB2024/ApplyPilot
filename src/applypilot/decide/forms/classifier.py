# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A tiny, dependency-free field classifier with an auditable rules baseline.

The model is multinomial logistic regression over binary word/character features.
It is trained only from the small synthetic builder below; no external corpus,
applicant data, or network service is used.
"""

from __future__ import annotations

import math
import re
import unicodedata
from dataclasses import dataclass
from hashlib import sha256
from typing import Iterable

UNKNOWN_SLOT = "unknown"


@dataclass(frozen=True)
class FieldControl:
    """Text and HTML metadata visible around one form control."""

    label: str = ""
    placeholder: str = ""
    name: str = ""
    control_id: str = ""
    control_type: str = "text"
    options: tuple[str, ...] = ()
    nearby_text: str = ""
    section_heading: str = ""

    def text(self) -> str:
        """Return a normalized model input containing every supported signal."""
        return " ".join(
            (
                self.label,
                self.placeholder,
                self.name.replace("_", " "),
                self.control_id.replace("_", " "),
                self.control_type,
                " ".join(self.options),
                self.nearby_text,
                self.section_heading,
            )
        ).lower()


@dataclass(frozen=True)
class SlotPrediction:
    """Predicted profile slot and model confidence; calibration is evaluated separately."""

    slot: str
    confidence: float


# Minimal clean-room builder examples. They are generic synthetic field descriptions,
# not copied from another autofill product or a person's application.
_TRAINING: dict[str, tuple[str, ...]] = {
    "contact.full_name": ("full name", "legal name", "your name name", "_systemfield_name"),
    "contact.preferred_name": ("preferred name", "name you go by", "chosen name"),
    "contact.first_name": ("first name given name", "legal first name", "first_name"),
    "contact.last_name": ("last name family name surname", "legal last name", "last_name"),
    "contact.email": ("email address", "your email", "email input email"),
    "contact.phone": ("phone number", "mobile telephone", "phone input tel"),
    "contact.address": ("street address home address", "address line 1", "mailing address"),
    "contact.city": ("city town", "current city", "address city"),
    "contact.country": ("country of residence", "country select", "current country"),
    "contact.region": ("state province region", "province state", "address region"),
    "contact.postal_code": ("zip code postal code", "postcode", "address postal code"),
    "links.github": ("github profile url", "github website", "github link"),
    "links.linkedin": ("linkedin profile url", "linkedin", "linkedin website"),
    "links.website": ("personal website portfolio url", "portfolio link", "website url"),
    "documents.resume": ("resume cv upload file", "attach resume", "curriculum vitae"),
    "documents.cover_letter": ("cover letter", "upload cover letter", "attach motivation letter"),
    "education.school": ("school university institution", "college name", "education school"),
    "education.degree": ("degree type qualification", "education degree", "highest degree"),
    "education.graduation_date": ("graduation date", "expected graduation month year", "degree end date"),
    "employment.company": ("company employer name", "previous employer", "employment company"),
    "employment.title": ("job title position", "current title", "employment role"),
    "screening.work_authorization": ("authorized to work work authorization", "legally authorized employment"),
    "screening.sponsorship": ("require visa sponsorship now or future", "immigration sponsorship", "sponsor work visa"),
    "screening.relocation": ("willing to relocate relocation", "open to moving", "relocate for this role"),
    "screening.start_date": ("available start date", "when can you begin", "earliest start date"),
    "screening.salary_expectations": (
        "salary expectation compensation desired",
        "expected pay",
        "desired salary range",
    ),
}


def _tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    features = {f"w:{word}" for word in words}
    compact = "".join(words)
    features.update(f"c:{compact[i : i + 3]}" for i in range(max(0, len(compact) - 2)))
    return features


def _bucket(feature: str, dimensions: int) -> int:
    return int.from_bytes(sha256(feature.encode()).digest()[:4], "big") % dimensions


class FieldClassifier:
    """Tiny hashed-feature logistic regression trained deterministically in memory."""

    def __init__(self, *, threshold: float = 0.45, dimensions: int = 512) -> None:
        self.threshold = threshold
        self.dimensions = dimensions
        self.slots = tuple(_TRAINING)
        self._known_words = {
            word for texts in _TRAINING.values() for text in texts for word in re.findall(r"[a-z0-9]+", text)
        } - {"input", "select", "text", "file"}
        self.weights = [[0.0] * dimensions for _ in self.slots]
        examples = [(text, slot) for slot, texts in _TRAINING.items() for text in texts]
        self._fit(examples)

    def _vector(self, text: str) -> set[int]:
        return {_bucket(feature, self.dimensions) for feature in _tokens(text)}

    def _fit(self, examples: Iterable[tuple[str, str]]) -> None:
        rows = [(self._vector(text), self.slots.index(slot)) for text, slot in examples]
        for epoch in range(100):
            rate = 0.35 / (1 + epoch / 35)
            for features, target in rows:
                scores = [sum(row[index] for index in features) for row in self.weights]
                peak = max(scores)
                exp = [math.exp(score - peak) for score in scores]
                total = sum(exp)
                for class_index, row in enumerate(self.weights):
                    error = (1.0 if class_index == target else 0.0) - exp[class_index] / total
                    for index in features:
                        row[index] += rate * error

    def classify(self, control: FieldControl) -> SlotPrediction:
        """Classify a control, returning ``unknown`` below the confidence threshold."""
        text = control.text()
        lexical_words = set(re.findall(r"[a-z0-9]+", text)) - {"input", "select", "text", "file"}
        features = self._vector(text)
        if not features or not lexical_words.intersection(self._known_words):
            return SlotPrediction(UNKNOWN_SLOT, 0.0)
        scores = [sum(row[index] for index in features) for row in self.weights]
        peak = max(scores)
        exp = [math.exp(score - peak) for score in scores]
        probabilities = [value / sum(exp) for value in exp]
        best = max(range(len(probabilities)), key=probabilities.__getitem__)
        confidence = probabilities[best]
        slot = self.slots[best] if confidence >= self.threshold else UNKNOWN_SLOT
        return SlotPrediction(slot, round(confidence, 6))


_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("screening.sponsorship", ("sponsor", "sponsorship", "sponorship")),
    # "The right to work" and "eligible to work" are A12's other wordings of the same fact (v4e).
    ("screening.work_authorization", ("authoriz", "authoris", "legally work", "right to work", "eligible to work")),
    ("screening.salary_expectations", ("salary", "compensation", "desired pay")),
    ("screening.relocation", ("relocat", "willing to move")),
    ("screening.start_date", ("start date", "available to start", "when can you begin", "when can you start")),
    ("education.graduation_date", ("graduat", "degree end date")),
    ("contact.first_name", ("first name", "given name", "first_name")),
    ("contact.last_name", ("last name", "surname", "family name", "last_name")),
    ("contact.preferred_name", ("preferred name", "chosen name", "name you go by")),
    ("contact.full_name", ("full name", "legal name", "_systemfield_name")),
    ("contact.email", ("email",)),
    ("contact.phone", ("phone", "telephone", "mobile")),
    ("links.linkedin", ("linkedin",)),
    ("links.github", ("github",)),
    ("links.website", ("portfolio", "website")),
    ("documents.cover_letter", ("cover letter", "motivation letter")),
    ("documents.resume", ("resume", "curriculum vitae", " cv ")),
    ("education.school", ("school", "university", "college")),
    ("education.degree", ("degree",)),
    ("employment.title", ("job title", "position title")),
    ("contact.city", ("city", "town")),
    ("contact.postal_code", ("zip code", "postal code", "postcode")),
    ("contact.region", ("state province", "province", "state/region")),
    ("contact.address", ("street address", "address line")),
)


def requests_completed_institution(label: str) -> bool:
    """A completed-school question needs its own fact, not a current school/date."""
    school_pattern = r"(?:schools?|universit(?:y|ies)|colleges?|institutions?)"
    if not re.search(rf"\b{school_pattern}\b", label, re.IGNORECASE):
        return False
    completed = re.search(
        r"\b(?:did\s+you\s+graduate|graduated)\s+from\b"
        rf"|\bfrom\s+(?:what|which)\s+{school_pattern}\b.*\b(?:did\s+you\s+graduate|have\s+you\s+graduated)\b",
        label, re.IGNORECASE,
    )
    if not completed:
        return False
    date_request = re.search(r"\b(?:when|(?:what|which)\s+(?:date|month|year))\b", label, re.IGNORECASE)
    return not (date_request and date_request.start() < completed.start())


def requests_code_sample(label: str) -> bool:
    """A work example is an applicant choice, not a generic profile link."""
    return bool(re.search(
        r"\b(?:samples? of (?:your )?(?:source )?code|(?:source )?code (?:samples?|examples?))\b",
        label, re.IGNORECASE,
    ))


def rules_baseline(control: FieldControl) -> SlotPrediction:
    """Return the first transparent keyword match, otherwise abstain."""
    # A site's job-search box is not an application field, and "Start date
    # year" beside an employer or school belongs to that history entry, not
    # to the applicant's availability.
    text = f"{control.label} {control.placeholder}"
    if requests_completed_institution(control.label) or requests_code_sample(control.label):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    if re.search(r"^\s*search\b|\bsearch (?:by|for) (?:a )?(?:job|role|title|keyword)", text, re.IGNORECASE) or \
            re.search(r"^\s*(?:start|end) date (?:month|year)\b", control.label, re.IGNORECASE):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    # The profile has no preferred surname or second email address; those
    # optional fields stay empty rather than repeat another answer.
    if re.search(r"\b(preferred|chosen)\b.*\b(last|family|sur)\s*name\b", control.label, re.IGNORECASE) or \
            re.search(r"\b(alternat\w*|secondary|backup|additional|other|university|school|college|student)\b.*\be-?mail\b",
                      control.label, re.IGNORECASE):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    if re.search(r"\b(preferred|chosen)\b.*\bname\b", control.label, re.IGNORECASE):
        return SlotPrediction("contact.preferred_name", 0.95)
    # "First and last name" contains "last name"; it asks for the whole name.
    if re.search(r"\bfirst\s*(?:and|&|/)\s*last\s+name\b|\bfull\s+(?:legal\s+)?name\b", control.label, re.IGNORECASE):
        return SlotPrediction("contact.full_name", 0.95)
    if control.label.strip().casefold().rstrip(" *:") in {"name", "your name"}:
        return SlotPrediction("contact.full_name", 0.95)
    # Choice labels are candidate answers, not evidence about the question.
    # Nearby DOM text and opaque vendor identifiers are useful model features,
    # but are not strong enough to authorize a value through keyword rules.
    text = " ".join((control.label, control.placeholder)).lower()
    # An explicit profile/link label or native URL control wins over incidental
    # username examples, while an explicit username request keeps its meaning.
    github_profile = bool(re.search(r"\bgithub\b", control.label, re.IGNORECASE)
                          and (control.control_type == "url" or re.search(r"\b(profile|url|link)\b", control.label, re.IGNORECASE))
                          and not re.search(r"\b(user\s*name|handle)\b", control.label, re.IGNORECASE))
    if not github_profile and (re.search(r"github.*\b(user\s*name|handle)\b", text) or (
        re.search(r"\bgithub\b", control.label, re.I) and re.search(r"\b(user\s*name|handle)\b", control.nearby_text, re.I)
    )):
        return SlotPrediction("links.github_username", 0.95)
    # "Website or GitHub", "GitHub or personal website": the link the label names first (section 3).
    site, github = (re.search(pattern, control.label, re.I) for pattern in (r"\b(?:website|portfolio)\b", r"\bgithub\b"))
    if site and github:
        return SlotPrediction("links.website" if site.start() < github.start() else "links.github", 0.95)
    # "Where is your university located?" is about the school, not the applicant.
    if re.search(r"\blocation of (?:your )?(?:current )?(?:university|school|college)\b", control.label, re.I):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    # Education wordings the keyword table misreads (section 3, rule 2.7).
    if re.search(r"\bwhen did you (?:begin|start)\b", control.label, re.I):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    if re.search(r"\b(?:program|degree)\b[^?.]{0,30}\bgraduating (?:from|with|in)\b", control.label, re.I):
        return SlotPrediction("education.degree", 0.95)
    if re.search(r"\bwhen (?:do|will) you (?:expect to |plan to )?(?:complete|finish|graduate)\b"
                 r"|\b(?:expected|anticipated) (?:completion|graduation)\b|\bcomplete your (?:current )?degree\b",
                 control.label, re.I):
        return SlotPrediction("education.graduation_date", 0.95)
    if (control.control_id == "country" and control.control_type == "custom-dropdown") or re.search(r"\bcountry code\b", control.label, re.I):
        return SlotPrediction("contact.phone_country_code", 0.95)
    # "Please confirm your current home address" asks for the whole address, not one line.
    # G2: a component of that address ("Home address: City", "Mailing address - Zip code") takes only its part.
    if re.search(r"\b(?:current|home|permanent|mailing) (?:home )?address\b", control.label, re.I) and \
            not re.search(r"\b(?:line|street|e-?mail|city|town|state|province|region|zip|postal|post ?code|country)\b",
                          control.label, re.I):
        return SlotPrediction("contact.full_address", 0.95)
    if re.search(r"\bcity and state\b", control.label, re.I):
        return SlotPrediction("contact.city_region", 0.95)
    if re.search(r"\bcurrent location\b", control.label, re.I):
        return SlotPrediction("contact.location", 0.95)
    # "From where do you intend to work?" asks where the applicant is, unless
    # it offers a working arrangement (remote, office, hybrid) to choose.
    if re.search(r"\bwhere (?:do|will) you (?:intend|plan|expect) to (?:work|be based)\b|"
                 r"\bwhere (?:are you|will you be) (?:currently )?(?:based|located)\b", control.label, re.I) and \
            not re.search(r"\b(?:remote|office|hybrid|relocat)", control.label, re.I):
        return SlotPrediction("contact.location", 0.95)
    # "What city will you be working from?" asks where the job is done, not
    # where the applicant lives: for an in-person role that is the office's
    # city, which only the applicant's own relocation decision settles.
    if re.search(r"\b(?:will|would) you (?:be )?(?:work|working) (?:from|in|out of)\b", control.label, re.I):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    if re.search(r"\bnotice\s+period\b", control.label, re.I):
        return SlotPrediction("availability.notice_period", 0.95)
    # Keying rule 2.4: another website, other or additional links, and "where can we learn more about you"
    # are the applicant's own choice (blank if optional), not his website.
    # G4a: so are additional profiles and a showcase of projects (2.4, 2.7), even when links are welcome.
    if re.search(r"^(?:any )?(?:other|additional) (?:urls?|links?|websites?)\b|\b(?:other|additional) links?\b"
                 r"|\bwhere can we learn more about you\b|\b(?:other|additional) (?:online |social )?profiles?\b"
                 r"|\bprojects?\b[^?.]{0,40}\bproud of\b|\bproud of\b[^?.]{0,40}\bprojects?\b", control.label.strip(), re.I):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    # G5: the applicant's year in school is his to give (2.7 / 2.11), not the school's name.
    if re.search(r"\b(?:what|which) year (?:of|in) (?:school|college|university|your (?:studies|program|degree))\b"
                 r"|\byear (?:of|in) (?:school|college|university|study)\b|\b(?:current )?(?:class|academic) (?:year|standing)\b"
                 r"|\bwhat year are you\b", control.label, re.I):
        return SlotPrediction(UNKNOWN_SLOT, 0.0)
    if re.search(r"^(?:what (?:is )?(?:your )?|please select (?:the )?)country\b", control.label.strip(), re.I):
        return SlotPrediction("contact.country", 0.95)
    # A bare "Country" is the applicant's own (a Workday "My Information" step), except where a
    # school, an employer or a phone number owns it.
    if re.search(r"(?:^|:\s*)country[ *:]*$", control.label.strip(), re.I) and control.control_type in {"select-one", "custom-dropdown", "text"} \
            and not re.search(r"\b(?:education|school|university|employment|experience|work history|employer|phone)\b",
                              " ".join((control.section_heading, control.name, control.control_id)), re.I):
        return SlotPrediction("contact.country", 0.95)
    # Some renderers repeat one label around required markers. Only two
    # identical current-employer questions qualify; keep every other word.
    company_label = re.sub(r"[\s*:✱]+", " ", control.label.casefold()).strip()
    repeated_company = re.fullmatch(r"(?P<label>(?:current|present) (?:company|employer)(?: name)?) (?P=label)", company_label)
    if repeated_company or re.fullmatch(r"(?:current|present|most recent|last)(?:\s*(?:/|or)\s*(?:last|most recent|previous))? "
                    r"(?:company|employer)(?: name)?[ *:✱]*", control.label.strip(), re.I) or (
        re.search(r"(?:^|:\s*)(?:company|employer)(?: name)?[ *:✱]*$", control.label.strip(), re.I)
        and re.search(r"\b(?:employment|experience|work history)\b",
                      " ".join((control.label, control.section_heading, control.name, control.control_id)), re.I)) or (
        re.search(r"\b(?:current|most recent|previous) (?:company|employer)\b", control.label, re.I)
        and re.search(r"\b(?:what|who|name)\b", control.label, re.I)
    ):
        return SlotPrediction("employment.company", 0.95)
    if control.label.strip().casefold().rstrip(" *:") in {"x", "x (fka twitter)", "twitter", "facebook"}:
        return SlotPrediction("links.facebook" if "facebook" in control.label.casefold() else "links.x", 0.95)
    # Upload titles use both "Resume" and "Résumé", including decomposed
    # accents. Fold accents only for the document rules on file controls.
    document_text = "".join(char for char in unicodedata.normalize("NFD", text) if not unicodedata.combining(char))
    for slot, terms in _RULES:
        stems = {"sponsor", "authoriz", "authoris", "relocat", "graduat"}
        candidate_text = document_text if control.control_type == "file" and slot.startswith("documents.") else text
        if any(re.search(r"\b" + re.escape(term.strip()) + (r"\w*\b" if term in stems else r"\b"), candidate_text) for term in terms):
            return SlotPrediction(slot, 0.8)
    return SlotPrediction(UNKNOWN_SLOT, 0.0)
