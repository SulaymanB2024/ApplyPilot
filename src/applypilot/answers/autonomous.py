# SPDX-License-Identifier: AGPL-3.0-only
"""Pure response proposals for a caller's explicitly authorized autonomous mode.

These are inferred/default responses, never human approvals or write proofs.
The caller retains policy, native-control, readback and submission authority.
"""
from __future__ import annotations

import calendar
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

from applypilot.answers.conditionals import yes_followup_parent_count
from applypilot.answers.employer_relationships import (
    standing_employer_relationship_choice,
    standing_international_rotation_choice,
)
from applypilot.answers.response_policy import is_decline_option
from applypilot.decide.forms.status_choices import resolve_status_choice

_Origin = Literal["inferred", "default", "declined"]


@dataclass(frozen=True)
class AutonomousResponse:
    value: Any
    origin: _Origin
    uncertainty: str
    source_fact_ids: tuple[str, ...] = ()


_LEGAL = re.compile(r"\b(?:consent|agree|certif\w*|attest\w*|signature|privacy|terms|arbitration|background check|marketing)\b", re.I)
_PROTECTED = re.compile(
    r"\b(?:password|credentials?|social security|ssn|passport|tax id|bank account|routing number|"
    r"credit card|date of birth|birthdate|born|age|gender|race|ethnic\w*|veteran\w*|disabil\w*|"
    r"medical|religion|sexual|citizen\w*|nationality|visa|sponsor\w*|work authori\w*|"
    r"gpa|grades?|salary|compensation|years? of|how many|how much|degree|diploma|enrolled|"
    r"graduat\w*|university|college|school|phone|e-?mail|address|legal name|full name|upload|resume|résumé)\b", re.I,
)
_NA = {"n/a", "not applicable", "does not apply"}
_MONTHS = {name.casefold(): number for number, name in enumerate(calendar.month_name) if name}
_MONTHS.update({name.casefold(): number for number, name in enumerate(calendar.month_abbr) if name})
_MONTH_PATTERN = "|".join(sorted(_MONTHS, key=len, reverse=True))


def _norm(value: Any) -> str:
    return " ".join(str(value or "").casefold().replace("’", "'").split()).strip(" .?!*")


def _fact(profile: Mapping, path: str) -> Any:
    for pending in profile.get("review_required", ()):
        key = str(pending).removeprefix("profile.")
        if path == key or path.startswith(key + ".") or key.startswith(path + "."):
            return None
    value: Any = profile
    for part in path.split("."):
        if isinstance(value, Mapping):
            value = value.get(part)
        elif isinstance(value, Sequence) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            return None
    return value


def _question(field: Mapping) -> str:
    label = field.get("label")
    if field.get("control_type") in {"radio", "checkbox"} and not field.get("option_label"):
        label = field.get("section_heading") or label
    return str(field.get("question") or label or field.get("section_heading") or "")


def _member_label(field: Mapping) -> str:
    return str(field.get("option_label") or field.get("native_label") or field.get("label") or "")


def _options(field: Mapping, all_fields: Sequence[Mapping]) -> tuple[str, ...] | None:
    raw = field.get("options", ())
    if isinstance(raw, str) or not isinstance(raw, Sequence):
        return None
    options = tuple(option for option in raw if isinstance(option, str) and option.strip())
    if len(options) != len(raw) or len({_norm(option) for option in options}) != len(options):
        return None
    if field.get("control_type") in {"radio", "checkbox"}:
        if not field.get("group_id") or len(options) < 2 or not all_fields:
            return None
        peers = [peer for peer in all_fields if peer.get("group_id") == field.get("group_id")
                 and peer.get("frame_index", 0) == field.get("frame_index", 0)]
        labels = [_member_label(peer) for peer in peers]
        if (len(peers) != len(options) or set(labels) != set(options)
                or len(set(labels)) != len(labels)
                or any(peer.get("frame_url") != field.get("frame_url")
                       or _question(peer) != _question(field)
                       or peer.get("control_type") != field.get("control_type") for peer in peers)):
            return None
    return options


def _response(field: Mapping, value: Any, origin: _Origin, uncertainty: str,
              sources: tuple[str, ...] = ()) -> AutonomousResponse | None:
    if field.get("control_type") in {"radio", "checkbox"}:
        if isinstance(value, str):
            value = value == _member_label(field)
        elif not isinstance(value, bool):
            return None
    return AutonomousResponse(value, origin, uncertainty, sources)


def _iso(value: Any) -> date | None:
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def _window(profile: Mapping, instructions: Mapping) -> tuple[date, date] | None:
    start, end = (_iso(instructions.get(key)) for key in ("availability_start", "availability_end"))
    if not start or not end or start > end:
        return None
    earliest = _iso(_fact(profile, "start_date.earliest"))
    latest = _iso(_fact(profile, "screening.latest_end_date"))
    start = max(start, earliest) if earliest else start
    end = min(end, latest) if latest else end
    return (start, end) if start <= end else None


def _requested_window(text: str, year: int) -> tuple[date, date] | None:
    dates = [_iso(item) for item in re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)]
    if dates and all(dates):
        return min(dates), max(dates)
    matches = list(re.finditer(rf"\b({_MONTH_PATTERN})(?:\s+(\d{{1,2}})(?:st|nd|rd|th)?)?(?:,?\s+(20\d{{2}}))?\b", text, re.I))
    bounds = []
    for match in matches:
        month = _MONTHS[match[1].casefold()]
        chosen_year = int(match[3]) if match[3] else year
        try:
            first = date(chosen_year, month, int(match[2]) if match[2] else 1)
            last = first if match[2] else date(chosen_year, month, calendar.monthrange(chosen_year, month)[1])
        except ValueError:
            return None
        bounds.append((first, last))
    return (min(item[0] for item in bounds), max(item[1] for item in bounds)) if bounds else None


def _recurring_office_preference(field: Mapping, question: str, profile: Mapping,
                                 preference: Mapping, options: Sequence[str]) -> AutonomousResponse | None:
    """An office-day preference makes no claim about dated availability."""
    if not re.search(r"\b(?:office|on[- ]?site|in[- ]person)\b", question, re.I) or not re.search(
        r"\b(?:able|willing|open|comfortable|can you|could you|will you)\b", question, re.I,
    ):
        return None
    # Compound factual, dated and relocation questions keep the existing rules.
    if re.search(
        rf"\b(?:{_MONTH_PATTERN}|20\d{{2}}|full[- ]?time|relocat\w*|travel|availab\w*|start|begin|end|"
        r"between|until|unless|except|not|never|unable|unwilling|experience|proficien\w*|speak|legally|"
        r"clearance|license|currently|already|live|resid\w*|located|overnight|hours?)\b|n't\b",
        question, re.I,
    ):
        return None
    days = re.search(
        r"\b([1-7]|one|two|three|four|five|six|seven)\s+days?\s+"
        r"(?:(?:per|a|/)\s*week\b|in[- ](?:the[- ]?)?office\b|on[- ]?site\b)", question, re.I,
    )
    if not days or preference.get("relocate_to_employer_city") is not True \
            or _fact(profile, "relocation.willing") is False:
        return None
    words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
    requested = int(days[1]) if days[1].isdigit() else words[days[1].casefold()]
    limits = [item for item in (_fact(profile, "screening.max_in_office_days_per_week"),
                                preference.get("office_days_per_week")) if type(item) is int and 0 <= item <= 7]
    if not limits:
        return None
    answer = "yes" if min(limits) >= requested else "no"
    offered = [option for option in options if _norm(option) == answer]
    if len(offered) != 1:
        return None
    return _response(field, offered[0], "inferred", "Recurring office attendance follows confirmed preferences; dates remain separate.",
                     ("instructions.confirmed_onsite_preference",))


def _neutral_conditional(field: Mapping, all_fields: Sequence[Mapping], profile: Mapping,
                         job: Mapping) -> tuple[str, ...]:
    """Only explicit parent IDs bind an explanation to negative standing answers."""
    count = yes_followup_parent_count(field.get("native_label") or _question(field))
    identifiers = field.get("conditional_parent_ids", ())
    if (count is None or isinstance(identifiers, str) or not isinstance(identifiers, Sequence)
            or len(identifiers) != count or not all(isinstance(item, str) and item for item in identifiers)
            or len(set(identifiers)) != count or field.get("field_id") in identifiers):
        return ()
    prior_path = "standing.employer_prior_employment"
    family_path = "standing.employer_family_affiliation"
    prior, family = _fact(profile, prior_path), _fact(profile, family_path)
    sources = set()
    for identifier in identifiers:
        matches = [item for item in all_fields if item.get("field_id") == identifier]
        if len(matches) != 1:
            return ()
        parent = matches[0]
        options = _options(parent, all_fields)
        if (options is None or parent.get("frame_index", 0) != field.get("frame_index", 0)
                or parent.get("frame_url") != field.get("frame_url")):
            return ()
        question = parent.get("native_label") if parent.get("control_type") != "radio" else None
        question = question or _question(parent)
        context = {"employer": str(job.get("employer", "")), "options": options,
                   "control_type": str(parent.get("control_type", ""))}
        choice = standing_employer_relationship_choice(question, **context, prior_employment=prior,
                                                        family_affiliation=family)
        if choice is None or _norm(choice) != "no":
            return ()
        if standing_employer_relationship_choice(question, **context, prior_employment=prior) == choice:
            sources.add(prior_path)
        elif standing_employer_relationship_choice(question, **context, family_affiliation=family) == choice:
            sources.add(family_path)
        else:
            sources.update((prior_path, family_path))
    return tuple(path for path in (prior_path, family_path) if path in sources)


def _narrative(question: str, profile: Mapping, job: Mapping,
               prior_examples: Sequence[str]) -> AutonomousResponse | None:
    if re.search(r"\b(?:led|leadership|managed|founded|invented|sole|independent|biggest|greatest|failure|conflict|challenge|team)\b", question, re.I):
        return None
    title, employer = (str(job.get(key) or "").strip() for key in ("title", "employer"))
    intent = f"I am interested in the {title} role" if title else "I am interested in this opportunity"
    if employer:
        intent += f" at {employer}"
    intent += " and would welcome the opportunity to contribute and learn."
    if re.search(r"\bwhy\b.*\b(?:interested|apply|join|work)|\bwhat\b.*\b(?:interests?|excites?|motivates?)\b", question, re.I):
        return AutonomousResponse(intent, "inferred", "Motivation inferred from application intent; no company expertise claimed.")
    if not re.search(r"\b(?:describe|share|tell|summari[sz]e|background|experience|project|skills)\b", question, re.I):
        return None
    # Targeted employer/role histories and quantified claims need their own facts.
    if re.search(r"\b(?:at|for|during|how many|how much|years?|months?)\b", question, re.I):
        return None
    examples = [(text.strip(), ()) for text in prior_examples if isinstance(text, str) and text.strip()]
    for index, experience in enumerate(profile.get("experience", ())):
        if not isinstance(experience, Mapping):
            continue
        for offset, bullet in enumerate(experience.get("bullets", ())):
            path = f"experience.{index}.bullets.{offset}.source"
            text = _fact(profile, path)
            if isinstance(bullet, Mapping) and isinstance(text, str) and text.strip():
                examples.append((text.strip(), (path,)))
    if not examples:
        return None
    topics = set(re.findall(r"[a-z]{3,}", question.casefold())) - {
        "please", "describe", "share", "tell", "about", "your", "you", "have", "with", "experience", "project", "background", "skills", "relevant", "worked",
    }
    relevant = [(text, sources) for text, sources in examples
                if not topics or topics & set(re.findall(r"[a-z]{3,}", text.casefold()))]
    if not relevant:
        return None
    text, sources = max(relevant, key=lambda item: len(topics & set(re.findall(r"[a-z]{3,}", item[0].casefold()))))
    return AutonomousResponse("A relevant example from my background: " + text, "inferred",
                              "Selected existing example; framing and relevance are inferred.", sources)


def propose_autonomous_response(
    field: Mapping, profile: Mapping, job: Mapping, *, instructions: Mapping,
    all_fields: Sequence[Mapping] = (), prior_examples: Sequence[str] = (), today: date | None = None,
) -> AutonomousResponse | None:
    """Propose a bounded answer; ``None`` leaves an unsupported field unfilled.

    No policy is loaded or activated here. The caller must authorize autonomous
    mode and bind this proposal to the original profile, job and native field.
    """
    question = _question(field)
    control_type = str(field.get("control_type", "text"))
    options = _options(field, all_fields)
    if options is None or control_type in {"file", "password", "hidden", "submit"}:
        return None
    native = " ".join(str(field.get(key) or "") for key in ("name", "control_id", "id"))
    native_tokens = re.sub(r"[^a-z0-9]", "", native.casefold())
    if re.search(r"password|passwd|socialsecurity|ssn|birthdate|dateofbirth|passport|taxid|bankaccount|creditcard|routingnumber|onetimecode|verificationcode|email|phone", native_tokens):
        return None
    authored = (field.get("section_heading") if control_type in {"radio", "checkbox"}
                else field.get("native_label") or field.get("label")) or question
    if (yes_followup_parent_count(str(authored)) is not None
            or re.match(r"\s*(?:\(\s*)?if\b", str(authored), re.I) or re.match(r"\s*if\b", question, re.I)):
        if _LEGAL.search(question + " " + native):
            return None
        if conditional_sources := _neutral_conditional(field, all_fields, profile, job):
            neutral = [option for option in options if _norm(option) in _NA]
            if len(neutral) == 1 or (not options and control_type in {"text", "textarea"}):
                return _response(field, neutral[0] if neutral else "N/A", "default",
                                 "Explicitly linked standing-No parents make this Yes explanation inapplicable.",
                                 conditional_sources)
        return None
    signature = re.search(r"signature|typed[_-]?name", native, re.I)
    if signature and _fact(profile, "standing.consents.typed_signature") is True:
        if re.search(r"\b(?:birth|start|end|available)\b", question, re.I):
            return None
        if re.search(r"signature[_-]?date|date[_-]?signature|signatureDate", native, re.I):
            if _norm(question) not in {"date", "signature date", "date of signature", "signed date", "current date", "today's date"}:
                return None
            return AutonomousResponse(today.isoformat(), "inferred", "Current signature date under explicit typed-signature consent.",
                                      ("standing.consents.typed_signature",)) if today is not None else None
        if re.search(r"\bdate\b", question, re.I):
            return None
        if _norm(question) not in {"signature", "typed signature", "electronic signature", "name", "full name",
                                   "legal name", "full legal name", "type your full name", "type your name"}:
            return None
        name = _fact(profile, "contact.full_name")
        return AutonomousResponse(name, "inferred", "Typed name under explicit typed-signature consent.",
                                  ("contact.full_name", "standing.consents.typed_signature")) if name else None
    if _LEGAL.search(question + " " + native):
        return None
    standing = standing_employer_relationship_choice(
        question, employer=str(job.get("employer", "")), options=options, control_type=control_type,
        prior_employment=_fact(profile, "standing.employer_prior_employment"),
        family_affiliation=_fact(profile, "standing.employer_family_affiliation"),
    )
    rotation = standing_international_rotation_choice(
        question, options=options, control_type=control_type,
        international_rotation=_fact(profile, "standing.employer_international_rotation"),
    )
    if standing or rotation:
        paths = ("standing.employer_prior_employment", "standing.employer_family_affiliation") if standing else ("standing.employer_international_rotation",)
        return _response(field, standing or rotation, "inferred", "Exact offered choice follows reviewed standing facts.",
                         tuple(path for path in paths if _fact(profile, path) is not None))
    status = resolve_status_choice(question, options, profile, control_type=control_type)
    if status is not None and status.value is not None:
        return _response(field, status.value, "inferred", "Exact offered choice follows reviewed status facts.", status.source_fact_ids)
    # An offered non-disclosure expresses no demographic or health fact, even
    # when the application requires a selection.
    declines = [option for option in options if is_decline_option(option)]
    if len(declines) == 1:
        return _response(field, declines[0], "declined", "Unknown information; offered non-disclosure selected.")
    if _PROTECTED.search(question):
        return None
    if "exposure" in question.casefold() and control_type == "checkbox":
        confirmed = instructions.get("confirmed_viking_exposures", ())
        if isinstance(confirmed, Sequence) and not isinstance(confirmed, str):
            selected = {option for option in options if option in confirmed}
            label = _member_label(field)
            if label in selected:
                return _response(field, True, "inferred", "This offered exposure is explicitly confirmed.", ("instructions.confirmed_viking_exposures",))
            if selected and _norm(label) == "none of the above":
                return _response(field, False, "inferred", "Confirmed positive exposures exclude none of the above.", ("instructions.confirmed_viking_exposures",))
        return None  # Omission never turns an unknown exposure into False.
    preference = instructions.get("confirmed_onsite_preference", {})
    preference = preference if isinstance(preference, Mapping) else {}
    office = _recurring_office_preference(field, question, profile, preference, options)
    if office is not None:
        return office
    window = _window(profile, preference)
    if re.search(r"\b(?:start|begin)\b", question, re.I) and re.search(r"\b(?:when|date|available|availability)\b", question, re.I):
        earliest = _iso(_fact(profile, "start_date.earliest"))
        value = earliest or (window[0] if window else None)
        requested = _requested_window(question, value.year) if value else None
        if value and (requested is None or requested[0] <= value <= requested[1]) and not options:
            return AutonomousResponse(value.isoformat(), "inferred", "Earliest reviewed availability; no preference beyond that date assumed.",
                                      ("start_date.earliest",) if earliest else ("instructions.confirmed_onsite_preference",))
        return None
    work = re.search(r"\b(?:on[- ]?site|in[- ]office|office|full[- ]time|relocat\w*|available|availability)\b", question, re.I)
    if work and window:
        if re.search(r"\b(?:not|never|unable|unwilling|except|unless|experience|proficien\w*|fluen\w*|speak|license|clearance|legally|travel|months?|years?)\b|n't\b", question, re.I):
            return None
        if re.search(r"\b(?:for|over)\s+(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve)\s+weeks?\b", question, re.I):
            return None
        requested = _requested_window(question, window[0].year)
        if requested is None:
            if re.search(rf"\b(?:{_MONTH_PATTERN}|winter|spring|summer|autumn|fall)\b|\d{{4}}-\d{{2}}-\d{{2}}", question, re.I):
                return None
            requested = _requested_window(str(job.get("description", "")), window[0].year)
        within = requested is not None and window[0] <= requested[0] <= requested[1] <= window[1]
        if not within:
            return None
        decisions = []
        if re.search(r"\brelocat\w*\b", question, re.I):
            target = re.search(r"\brelocat\w* to (.+?)(?=\s+(?:from|for|during|between|and)\b|[?.]|$)", question, re.I)
            if target:
                location = _norm(job.get("location"))
                if not location or _norm(target[1]) not in location:
                    return None
            decisions.append(_fact(profile, "relocation.willing") if _fact(profile, "relocation.willing") is not None else preference.get("relocate_to_employer_city"))
        if re.search(r"\bfull[- ]time\b", question, re.I):
            known = _fact(profile, "screening.full_program_availability")
            decisions.append(known if known is not None else preference.get("full_time"))
        if re.search(r"\b(?:on[- ]?site|in[- ]office|office)\b", question, re.I):
            limits = [item for item in (_fact(profile, "screening.max_in_office_days_per_week"), preference.get("office_days_per_week"))
                      if type(item) is int and 0 <= item <= 7]
            day_words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7}
            days = re.search(r"\b([1-7]|one|two|three|four|five|six|seven)\s+days?\s*(?:per|a|/)\s*week\b", question, re.I)
            if not days and re.search(r"\bdaily\b|\bevery day\b|\bdays?\s*(?:per|a|/)\s*week\b", question, re.I):
                return None
            count = (int(days[1]) if days[1].isdigit() else day_words[days[1].casefold()]) if days else 1
            decisions.append(min(limits) >= count if limits else None)
        if not decisions and re.search(r"\bavailab\w*\b", question, re.I):
            decisions.append(True)
        if decisions and all(type(item) is bool for item in decisions):
            answer = "Yes" if all(decisions) else "No"
            offered = [option for option in options if _norm(option) == answer.casefold()]
            if len(offered) == 1:
                return _response(field, offered[0], "inferred", "Preference applies only within the confirmed availability window.",
                                 ("instructions.confirmed_onsite_preference",))
        return None
    if options and re.fullmatch(r"(?:are you |would you be )?(?:willing|open|comfortable) (?:to |with )?learn(?:ing)?(?: new (?:tools|skills|technologies))?\??", question.strip(), re.I):
        yes = [option for option in options if _norm(option) == "yes"]
        if len(yes) == 1:
            return _response(field, yes[0], "default", "Willingness to learn inferred from application intent.")
    if not field.get("required") or options or control_type not in {"text", "textarea"}:
        return None
    return _narrative(question, profile, job, prior_examples)
