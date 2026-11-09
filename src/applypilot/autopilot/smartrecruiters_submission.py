# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Bind SmartRecruiters' numeric listing to its OneClick publication and payload."""
from __future__ import annotations

import re
from collections.abc import Mapping
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from applypilot.platforms import PlatformMatch, https_origin

_ORIGIN = "https://jobs.smartrecruiters.com"
_UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
_TENANT = r"[a-z0-9][a-z0-9_-]*"
_PROFILE_IDS = {
    "firstName": {"firstName", "first-name-input"},
    "lastName": {"lastName", "last-name-input"},
    "email": {"email", "email-input", "confirm-email-input", "emailConfirmation"},
    "phoneNumber": {"phoneNumber", "phone-number", "phone-number-input"},
}
_WEB_IDS = {
    "facebook": {"facebook", "facebook-input"},
    "linkedIn": {"linkedIn", "linkedin-input"},
    "twitter": {"twitter", "twitter-input"},
    "website": {"website", "website-input"},
}
_PROFILE_KEYS = {*_PROFILE_IDS, "location", "experience", "education", "web", "resume", "avatar", "attachments"}
_BODY_KEYS = {
    "profile", "metadata", "messageToEmployer", "answers", "consent", "consentDecision",
    "seekToken", "creator", "serverTrackingParams", "utmTracking", "lineProfile",
    "seonSessionId", "enableDataDomeIntegration",
}
_METADATA_KEYS = {"lid", "rsid", "sid", "internalApplication", "utmSource", "dataFeed", "correlationId"}

# The published OneClick widgets expose their own definition, committed
# autocomplete item and uploaded document. Read the controls' composed
# ancestors so an unrelated option or attachment cannot supply the evidence.
SMARTRECRUITERS_FIELD = r"""
const smartRecruitersField = el => {
  for (let node = el; node; node = node.parentElement || node.getRootNode().host) {
    if (node.localName.startsWith('sr-question-field-')) {
      const q = node.question;
      if (!q?.id || q.fields?.length !== 1 || !q.fields[0]?.id) return {};
      return {questionId:q.id, fieldId:q.fields[0].id, choices:q.fields[0].values || [],
        checkbox:node.localName === 'sr-question-field-checkbox'};
    }
    if (node.matches('spl-dropzone[data-test="resume-upload"]')) {
      const file = node.files?.length === 1 ? node.files[0] : null;
      return file ? {key:'resume', file:{fileId:file.fileId, fileName:file.fileName,
        attachmentType:file.attachmentType}} : {key:'resume'};
    }
    if (node.matches('[data-test="personal-info-location"]')) {
      const widget = node.querySelector('spl-autocomplete');
      return {key:'location', location:widget?.value, displayed:widget?.value?.text || el.value};
    }
    if (node.matches('[data-test="personal-info-phone"]')) return {key:'phoneNumber'};
    if (node.matches('oc-hiring-manager-message')) return {key:'messageToEmployer'};
    if (node.matches('spl-checkbox[data-test="consent-box"]')) {
      return {consentScope:node.attrName || el.name};
    }
  }
  return {};
};
"""


def _publication_path(binding: PlatformMatch, publication: str) -> str | None:
    if (binding.platform_id != "smartrecruiters" or _ORIGIN not in binding.application_origins
            or not re.fullmatch(_TENANT, binding.tenant) or not isinstance(publication, str)
            or not re.fullmatch(_UUID, publication)):
        return None
    if binding.publication_id and binding.publication_id != publication:
        return None
    if not re.fullmatch(r"[0-9]+", binding.posting_id) and binding.posting_id != publication:
        return None
    return f"/company/{binding.tenant}/publication/{publication}"


def publication_from_listing(page, binding: PlatformMatch) -> str | None:
    """Read the unique publication UUID from the bound public listing."""
    url = page.url
    if (binding.platform_id != "smartrecruiters" or not re.fullmatch(r"[0-9]+", binding.posting_id)
            or not binding.same_application(url)
            or not re.fullmatch(rf"/{re.escape(binding.tenant)}/{binding.posting_id}(?:-[^/]+)?/?",
                                urlsplit(url).path, re.IGNORECASE)):
        return None
    values = page.locator('head meta[name="job-posting-id"]').evaluate_all(
        'nodes => nodes.map(node => node.getAttribute("content"))'
    )
    if page.url != url or not isinstance(values, list) or len(values) != 1 or not _publication_path(binding, values[0]):
        return None
    return values[0]


def publication_url(binding: PlatformMatch, publication: str) -> str | None:
    path = _publication_path(binding, publication)
    return f"{_ORIGIN}/oneclick-ui{path}?dcr_ci={binding.tenant}" if path else None


def _matches_route(url: str, binding: PlatformMatch, publication: str, prefix: str, suffix: str = "") -> bool:
    path = _publication_path(binding, publication)
    if not path or https_origin(url) != _ORIGIN:
        return False
    parsed = urlsplit(url)
    # The tenant identifier is case-insensitive. The authored route and
    # publication UUID are exact, with no other query or redirect accepted.
    route = rf"{re.escape(prefix)}/company/(?i:{re.escape(binding.tenant)})/publication/{publication}{suffix}"
    query = parse_qsl(parsed.query, keep_blank_values=True)
    return (re.fullmatch(route, parsed.path) is not None and not parsed.fragment
            and (not query or (len(query) == 1 and query[0][0] == "dcr_ci"
                               and query[0][1].casefold() == binding.tenant)))


def publication_application_matches(binding: PlatformMatch, publication: str, url: str) -> bool:
    return _matches_route(url, binding, publication, "/oneclick-ui")


def publication_request_matches(binding: PlatformMatch, publication: str, request) -> bool:
    return request.method == "POST" and _matches_route(
        request.url, binding, publication, "/oneclick-ui/api", "/application"
    )


def publication_confirmation_matches(binding: PlatformMatch, publication: str, url: str) -> bool:
    return _matches_route(url, binding, publication, "/oneclick-ui", "/success")


def _question_answers(answers):
    if not isinstance(answers, list):
        return None
    indexed = {}
    seen = set()
    for question in answers:
        if not isinstance(question, dict) or set(question) != {"questionId", "records"}:
            return None
        question_id, records = question["questionId"], question["records"]
        if not isinstance(question_id, str) or not question_id or question_id in seen:
            return None
        seen.add(question_id)
        if not isinstance(records, list) or len(records) > 1:
            return None
        for record in records:
            if not isinstance(record, dict) or set(record) != {"fields"} or not isinstance(record["fields"], list):
                return None
            for field in record["fields"]:
                if not isinstance(field, dict) or set(field) != {"id", "values"}:
                    return None
                field_id, values = field["id"], field["values"]
                if (not isinstance(field_id, str) or not field_id or (question_id, field_id) in indexed
                        or not isinstance(values, list) or any(type(value) not in {str, bool, int} for value in values)):
                    return None
                indexed[question_id, field_id] = values
    return indexed


def _expected_question(field, evidence):
    value = field.get("value")
    if evidence.get("checkbox") is True:
        return (["1"] if value else []) if type(value) is bool else None
    expected = value if isinstance(value, list) else [value]
    if not expected or any(type(item) not in {str, bool, int} for item in expected):
        return None
    choices = evidence.get("choices", [])
    if not choices:
        return expected
    if not isinstance(choices, list) or any(not isinstance(choice, dict) for choice in choices):
        return None
    selected = []
    for item in expected:
        matches = [choice["id"] for choice in choices
                   if item == choice.get("label") and isinstance(choice.get("id"), str)]
        if len(matches) != 1:
            return None
        selected.extend(matches)
    return selected


def _typed_values(values):
    return sorted((type(value).__name__, str(value)) for value in values)


def _profile_matches(key, expected, actual, field, evidence):
    if key == "phoneNumber":
        if isinstance(actual, dict):
            actual = actual.get("value")
        return (isinstance(expected, str) and isinstance(actual, str) and bool(re.sub(r"\D", "", expected))
                and re.sub(r"\D", "", actual) == re.sub(r"\D", "", expected))
    if key == "location":
        location, displayed = evidence.get("location"), evidence.get("displayed")
        return (isinstance(location, dict) and isinstance(location.get("id"), str) and bool(location["id"])
                and isinstance(expected, str) and isinstance(displayed, str)
                and expected.strip().casefold() == displayed.strip().casefold() and actual == location)
    if key == "resume":
        accepted = evidence.get("file")
        if field.get("kind") != "file" or not isinstance(expected, str) or not isinstance(accepted, dict):
            return False
        filename = Path(expected).name
        names = field.get("files")
        return (isinstance(actual, dict) and bool(filename) and (not names or names == [filename])
                and accepted.get("fileName") == filename and bool(accepted.get("fileId"))
                and bool(accepted.get("attachmentType"))
                and all(type(actual.get(name)) is type(value) and actual.get(name) == value
                        for name, value in accepted.items()))
    return isinstance(expected, str) and isinstance(actual, str) and expected == actual


def _web_value(key, value):
    if not isinstance(value, str):
        return None
    if key in {"facebook", "linkedIn"}:
        value = value.lower()
        return value if value.startswith("http") else "https://" + value
    return value.removeprefix("@") if key == "twitter" else value


def publication_payload_matches(fields: tuple[Mapping, ...], payload) -> bool:
    """Compare verified values to exact owned OneClick wire fields."""
    if not fields or not isinstance(payload, dict) or set(payload) - _BODY_KEYS:
        return False
    profile = payload.get("profile")
    metadata = payload.get("metadata")
    if (not isinstance(profile, dict) or set(profile) - _PROFILE_KEYS
            or not isinstance(metadata, dict) or set(metadata) - _METADATA_KEYS
            or payload.get("consent") is not True):
        return False
    answers = _question_answers(payload.get("answers"))
    if answers is None:
        return False
    consent = payload.get("consentDecision")
    if not isinstance(consent, dict) or set(consent) - {
        "changingConsentAvailable", "confirmedByScope", "confirmedByCustomScopeId",
    }:
        return False
    scopes = consent.get("confirmedByScope", {})
    custom_scopes = consent.get("confirmedByCustomScopeId", {})
    if not isinstance(scopes, dict) or not isinstance(custom_scopes, dict) or set(scopes) & set(custom_scopes):
        return False
    decisions = {**scopes, **custom_scopes}
    if any(value is not None and type(value) is not bool for value in decisions.values()):
        return False

    web = profile.get("web")
    if web is None:
        web = {}
    if not isinstance(web, dict) or set(web) - set(_WEB_IDS):
        return False
    used_profile, used_web, used_answers, used_scopes = {"web"}, set(), set(), set()
    matched_message = False
    for field in fields:
        evidence = field.get("smartrecruiters") or {}
        if not isinstance(evidence, dict):
            return False
        if "questionId" in evidence:
            key = evidence["questionId"], evidence.get("fieldId")
            if not all(isinstance(part, str) and part for part in key):
                return False
            expected = _expected_question(field, evidence)
            actual = answers.get(key)
            if (key in used_answers or expected is None or actual is None
                    or _typed_values(expected) != _typed_values(actual)):
                return False
            used_answers.add(key)
            continue
        if "consentScope" in evidence:
            scope, expected = evidence["consentScope"], field.get("value")
            if not isinstance(scope, str) or type(expected) is not bool:
                return False
            if scope == "noPolicy" and scope not in decisions:
                if expected is not True:
                    return False
            elif decisions.get(scope) is not expected:
                return False
            used_scopes.add(scope)
            continue
        key = evidence.get("key")
        if key == "messageToEmployer":
            if not _profile_matches(key, field.get("value"), payload.get(key), field, evidence):
                return False
            matched_message = True
            continue
        if key is None:
            ids = field.get("ids") or ()
            keys = [name for name, aliases in _PROFILE_IDS.items() if aliases.intersection(ids)]
            web_keys = [name for name, aliases in _WEB_IDS.items() if aliases.intersection(ids)]
            if web_keys:
                if keys or len(web_keys) != 1:
                    return False
                web_key = web_keys[0]
                expected = _web_value(web_key, field.get("value"))
                if not expected or web.get(web_key) != expected:
                    return False
                used_web.add(web_key)
                continue
            key = keys[0] if len(keys) == 1 else None
        if not key or key not in _PROFILE_KEYS or not _profile_matches(
            key, field.get("value"), profile.get(key), field, evidence
        ):
            return False
        used_profile.add(key)

    return (all(key in used_profile or value in (None, "", [], {}) for key, value in profile.items())
            and all(key in used_web or value in (None, "") for key, value in web.items())
            and all(key in used_answers or not values for key, values in answers.items())
            and all(key in used_scopes or value is not True for key, value in decisions.items())
            and (matched_message or payload.get("messageToEmployer") in (None, "")))
