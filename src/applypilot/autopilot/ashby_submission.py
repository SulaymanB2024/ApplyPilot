# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Verify Ashby's staged browser form before releasing its final mutation."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import parse_qs, unquote, urlsplit

from applypilot.platforms import PlatformMatch

_POSTING = "ApiJobPosting"
_GEO = "ApiAutocompleteGeoLocation"
_UPLOAD = "ApiCreateFileUploadHandle"
_SINGLE = "ApiSubmitSingleApplicationFormAction"
_MULTIPLE = "ApiSubmitMultipleFormsAction"
_STAGE_RESULTS = {
    "ApiSetFormValue": ("setFormValue", "value"),
    "ApiSetFormValueToFile": ("setFormValueToFile", "fileHandle"),
    "ApiAddManyFilesToFormValue": ("formRender", "fileHandles"),
    "ApiRemoveFileFromFormValue": ("formRender", "fileId"),
}
_ROOTS = {
    _POSTING: "jobPosting",
    _GEO: r"result\s*:\s*autocompleteGeoLocation",
    _UPLOAD: r"fileUploadHandle\s*:\s*createFileUploadHandle",
    _SINGLE: r"submitApplicationFormAction\s*:\s*submitSingleApplicationFormAction",
    _MULTIPLE: "submitMultipleFormsAction",
    "ApiSetFormValue": "setFormValue",
    "ApiSetFormValueToFile": "setFormValueToFile",
    "ApiAddManyFilesToFormValue": r"formRender\s*:\s*addManyFilesToFormValue",
    "ApiRemoveFileFromFormValue": r"formRender\s*:\s*removeFileFromFormValue",
}
_FINAL_OPTIONS = {"recaptchaToken", "sourceAttributionCode", "viewedAutomatedProcessingLegalNoticeRuleId",
                  "deviceFingerprint", "applicationRequestId"}
_ARGUMENT = re.compile(r"([A-Za-z_]\w*)\s*:\s*\$([A-Za-z_]\w*)")


def _final_arguments(selection: str, operation: str) -> bool:
    arguments, close, fields = selection.partition(")")
    pairs = _ARGUMENT.findall(arguments)
    keys = {name for name, _variable in pairs}
    common = {"organizationHostedJobsPageName", "jobPostingId", "recaptchaToken"}
    required = (common | {"formRenderIdentifier", "formDefinitionIdentifier", "actionIdentifier"}
                if operation == _SINGLE else common | {"applicationFormRenderIdentifier", "surveyIdentifiers",
                    "applicationFormDefinitionIdentifier", "applicationFormActionIdentifier"})
    if (not close or _ARGUMENT.sub("", arguments).strip(" ,\t\r\n") or len(keys) != len(pairs)
            or any(name != variable for name, variable in pairs)
            or not required <= keys <= (required | _FINAL_OPTIONS)):
        return False
    fields = fields.lstrip()
    if not fields.startswith("{") or '"' in fields or "#" in fields:
        return False
    depth = 0
    for index, char in enumerate(fields):
        depth += (char == "{") - (char == "}")
        if depth == 0:
            tail = fields[index + 1:].lstrip()
            # Exactly one root field. The printed document can include its fragments.
            return tail.startswith("}") and (not tail[1:].strip() or tail[1:].lstrip().startswith("fragment "))
    return False


def _same_value(left: Any, right: Any) -> bool:
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def _staged_file(value: Any) -> tuple[str, str]:
    file_id, filename = value["id"], value["filename"]
    if not isinstance(file_id, str) or not file_id or not isinstance(filename, str) or not filename:
        raise ValueError("unrecognized Ashby file")
    return file_id, filename


@dataclass
class _Form:
    identifier: str
    definition: str | None
    action: str
    paths: set[str] = field(default_factory=set)
    values: dict[str, Any] = field(default_factory=dict)
    files: dict[str, tuple[tuple[str, str], ...]] = field(default_factory=dict)
    choices: dict[str, tuple[str, list[dict[str, Any]]]] = field(default_factory=dict)

    @classmethod
    def read(cls, data: Mapping[str, Any]) -> _Form:
        identifier, definition = data["id"], data.get("sourceFormDefinitionId")
        action = data["formControls"][0]["identifier"]
        if (not isinstance(identifier, str) or not identifier or not isinstance(action, str) or not action
                or (definition is not None and not isinstance(definition, str))):
            raise ValueError("unrecognized Ashby form identity")
        result = cls(identifier, definition, action)
        for section in data["sections"]:
            if section.get("isHidden"):
                continue
            for entry in section["fieldEntries"]:
                if entry.get("isHidden"):
                    continue
                definition = entry["field"]
                if isinstance(definition, str):
                    definition = json.loads(definition)
                path = definition["path"]
                if not isinstance(path, str) or not path or path in result.paths:
                    raise ValueError("ambiguous Ashby field path")
                result.paths.add(path)
                options = definition.get("selectableValues")
                if isinstance(options, list) and options and isinstance(entry.get("id"), str):
                    result.choices[path] = entry["id"], options
                value = entry.get("fieldValue")
                if value is None:
                    continue
                kind = value["__typename"]
                if kind == "JSONBox":
                    result.values[path] = value["value"]
                elif kind == "File":
                    result.files[path] = (_staged_file(value),)
                elif kind == "FileList":
                    result.files[path] = tuple(_staged_file(file) for file in value["files"])
                else:
                    raise ValueError("unrecognized Ashby field value")
        return result

    @property
    def identity(self) -> tuple[str, str | None, str]:
        return self.identifier, self.definition, self.action


class AshbySubmissionEvidence:
    """Keep one page's provider-confirmed form state in memory until it closes."""

    def __init__(self, binding: PlatformMatch):
        self.binding = binding
        self._forms: tuple[_Form, ...] = ()
        self._frame: Any = None
        self._pending: dict[int, tuple[Any, str, dict[str, Any]]] = {}
        self._arrived: set[int] = set()
        self._responses: dict[int, Mapping[str, Any] | None] = {}
        self._handles: dict[str, str] = {}
        self._locations: dict[str, set[str]] = {}
        self._verified_files: dict[tuple[str, str], tuple[tuple[str, str], ...]] = {}
        self._invalid = False
        self._accepted: Any = None

    def _operation(self, request: Any) -> tuple[str, dict[str, Any]] | None:
        parts = urlsplit(request.url)
        if (self.binding.platform_id != "ashby" or parts.scheme != "https"
                or parts.netloc not in {"jobs.ashbyhq.com", "jobs.ashbyhq.com:443"}
                or parts.path != "/api/non-user-graphql" or request.method != "POST"
                or "application/json" not in request.headers.get("content-type", "").lower()):
            return None
        frame = request.frame
        if not self.binding.same_application(frame.url) or (self._frame is not None and frame is not self._frame):
            return None
        body = json.loads(request.post_data or "")
        if not isinstance(body, dict) or not isinstance(body.get("operationName"), str):
            return None
        operation = body["operationName"]
        if operation == "ApiAutofillApplicationFormWithUploadedResume":
            raise ValueError("unverified Ashby bulk form update")
        root = _ROOTS.get(operation)
        if root is None:
            return None
        variables = body["variables"]
        if (parse_qs(parts.query) != {"op": [operation]} or set(body) != {"operationName", "query", "variables"}
                or not isinstance(variables, dict)):
            raise ValueError("unrecognized Ashby request")
        keyword = "query" if operation in {_POSTING, _GEO} else "mutation"
        document = body["query"]
        match = re.match(rf"^\s*{keyword}\s+{operation}\s*\([^{{]*\)\s*{{\s*{root}\s*\(", document)
        if not match or (operation in {_SINGLE, _MULTIPLE} and not _final_arguments(document[match.end():], operation)):
            raise ValueError("unrecognized Ashby operation document")
        tenant = variables.get("organizationHostedJobsPageName")
        if operation != _GEO and (not isinstance(tenant, str)
                                 or unquote(tenant).casefold() != unquote(self.binding.tenant).casefold()):
            raise ValueError("Ashby tenant mismatch")
        return operation, variables

    def observe_request(self, request: Any) -> None:
        """Track in-flight saves, including responses that fail to arrive."""
        try:
            identified = self._operation(request)
            if identified is None:
                return
            operation, variables = identified
            if operation in {_SINGLE, _MULTIPLE}:
                return
            if (operation == _GEO and self._frame is None
                    and not any(pending == _POSTING for _, pending, _ in self._pending.values())):
                return
            if operation in _STAGE_RESULTS or operation == _POSTING:
                form_id = variables.get("formRenderIdentifier")
                for request_id, (_, pending, data) in self._pending.items():
                    if request_id in self._arrived or (pending not in _STAGE_RESULTS and pending != _POSTING):
                        continue
                    if _POSTING in {operation, pending} or data.get("formRenderIdentifier") == form_id:
                        if operation != "ApiSetFormValue" or (operation, variables) != (pending, data):
                            self._invalid = True
            self._pending[id(request)] = (request, operation, variables)
        except Exception:
            self._invalid = True

    def observe(self, response: Any) -> None:
        """Read provider results and apply the writes in browser request order."""
        request_id = id(response.request)
        pending = self._pending.get(request_id)
        if pending is None:
            return
        self._arrived.add(request_id)
        try:
            self._responses[request_id] = self._response_data(response)
        except Exception:
            self._responses[request_id] = None
        self._drain()

    def observe_failure(self, request: Any) -> None:
        request_id = id(request)
        if request_id in self._pending:
            self._responses[request_id] = None
            self._drain()

    def _drain(self) -> None:
        while self._pending:
            first = next(iter(self._pending))
            if first not in self._responses:
                break
            request, operation, variables = self._pending.pop(first)
            data = self._responses.pop(first)
            self._arrived.discard(first)
            try:
                if data is None:
                    raise ValueError("Ashby response was unavailable")
                if operation == _POSTING:
                    self._bind_posting(variables, data["jobPosting"])
                    self._frame = request.frame
                elif operation == _GEO:
                    self._bind_geo(variables, data["result"])
                elif operation == _UPLOAD:
                    self._bind_upload(variables, data["fileUploadHandle"])
                else:
                    self._stage(operation, variables, data)
            except Exception:
                # A rejected or unreadable save cannot establish the current staged state.
                if operation != _GEO:
                    self._invalid = True

    @staticmethod
    def _response_data(response: Any) -> Mapping[str, Any]:
        payload = response.json() if response.status == 200 else {}
        if not isinstance(payload, dict) or payload.get("errors") or not isinstance(payload.get("data"), dict):
            raise ValueError("Ashby response did not acknowledge operation")
        return payload["data"]

    def _bind_posting(self, variables: dict[str, Any], data: Mapping[str, Any]) -> None:
        if (set(variables) != {"organizationHostedJobsPageName", "jobPostingId"}
                or variables["jobPostingId"] != self.binding.posting_id or data["id"] != self.binding.posting_id):
            raise ValueError("Ashby posting mismatch")
        forms = tuple(_Form.read(form) for form in [data["applicationForm"], *data["surveyForms"]])
        if len({form.identifier for form in forms}) != len(forms):
            raise ValueError("ambiguous Ashby form identity")
        self._forms = forms
        self._handles.clear()
        self._verified_files.clear()

    def _bind_upload(self, variables: dict[str, Any], data: Mapping[str, Any]) -> None:
        handle, filename = data["handle"], variables["filename"]
        if (set(variables) != {"organizationHostedJobsPageName", "fileUploadContext", "filename", "contentType",
                               "contentLength"} or variables["fileUploadContext"] != "NonUserFormEngine"
                or not isinstance(handle, str) or not handle or not isinstance(filename, str) or not filename
                or not isinstance(variables["contentLength"], int) or variables["contentLength"] <= 0):
            raise ValueError("unrecognized Ashby upload handle")
        self._handles[handle] = filename

    def _bind_geo(self, variables: dict[str, Any], data: Mapping[str, Any]) -> None:
        if set(variables) != {"text", "locationTypes"} or not isinstance(variables["text"], str):
            return
        for suggestion in data["suggestions"]:
            name, provider_id = suggestion["name"], suggestion["geoLocationPath"][-1]["providerLocationId"]
            if isinstance(name, str) and name and isinstance(provider_id, str) and provider_id:
                self._locations.setdefault(name, set()).add(provider_id)

    def _stage(self, operation: str, variables: dict[str, Any], data: Mapping[str, Any]) -> None:
        result, argument = _STAGE_RESULTS[operation]
        form_id, path = variables["formRenderIdentifier"], variables["path"]
        old = next(form for form in self._forms if form.identifier == form_id)
        expected_keys = {"organizationHostedJobsPageName", "formRenderIdentifier", "path", argument}
        if argument != "fileId":
            if "formDefinitionIdentifier" in variables or old.definition is not None:
                expected_keys.add("formDefinitionIdentifier")
            if variables.get("formDefinitionIdentifier") != old.definition:
                raise ValueError("Ashby stage definition mismatch")
        if argument == "value" and "value" not in variables:
            expected_keys.remove("value")
        raw = data[result]
        updated = _Form.read(raw)
        if (set(variables) != expected_keys or updated.identity != old.identity or raw.get("formErrors")
                or raw.get("errorMessages")):
            raise ValueError("Ashby stage readback mismatch")
        key = (form_id, path)
        if argument == "value":
            if (path not in updated.paths or path in updated.files
                    or not _same_value(variables.get("value"), updated.values.get(path))):
                raise ValueError("Ashby staged field value mismatch")
            value = updated.values.get(path)
            if (isinstance(value, dict) and set(value) == {"text", "providerLocationId"}
                    and not self._location_matches(value, value["text"])):
                raise ValueError("Ashby staged location is not a verified suggestion")
        else:
            previous = self._verified_files.get(key, ())
            current = updated.files.get(path, ())
            if argument == "fileId":
                known = tuple(file for file in previous if file[0] != variables[argument])
                if current != known:
                    raise ValueError("Ashby file removal mismatch")
            else:
                handles = variables[argument] if argument == "fileHandles" else [variables[argument]]
                known = previous if argument == "fileHandles" else ()
                if not isinstance(handles, list) or not handles or len(set(handles)) != len(handles):
                    raise ValueError("unrecognized Ashby staged file handles")
                if (len(current) != len(known) + len(handles) or current[:len(known)] != known
                        or [name for _, name in current[len(known):]] != [self._handles[h] for h in handles]):
                    raise ValueError("Ashby staged file mismatch")
                for handle in handles:
                    del self._handles[handle]
            self._verified_files[key] = current
        self._forms = tuple(updated if form is old else form for form in self._forms)

    @staticmethod
    def _option_index(field: Mapping[str, Any], entry_id: str, size: int) -> int | None:
        prefix = re.escape(entry_id)
        indices = {int(match.group(1)) for value in field["ids"]
                   if (match := re.fullmatch(rf"{prefix}-labeled-(?:radio|checkbox)-(\d+)", value))}
        return next(iter(indices)) if len(indices) == 1 and max(indices) < size else None

    def _choice_matches(self, field: Mapping[str, Any], path: str, actual: Any,
                        choice: tuple[str, list[dict[str, Any]]], fields: tuple[Mapping[str, Any], ...]) -> bool:
        entry, options = choice
        expected = field.get("value")
        if field.get("kind") in {"radio", "checkbox"} and isinstance(expected, bool):
            index = self._option_index(field, entry, len(options))
            if index is None:
                return False
            if field["kind"] == "radio":
                return _same_value(actual, options[index]["value"]) is expected
            selected = []
            for item in fields:
                if item.get("kind") != "checkbox" or item.get("value") is not True or path not in item["ids"]:
                    continue
                item_index = self._option_index(item, entry, len(options))
                if item_index is None:
                    return False
                selected.append(options[item_index]["value"])
            return isinstance(actual, list) and sorted(map(json.dumps, actual)) == sorted(map(json.dumps, selected))
        if isinstance(expected, str):
            label = field.get("committed_display") or expected
            matches = [option["value"] for option in options if option.get("label") == label]
            return len(matches) == 1 and _same_value(actual, matches[0])
        return False

    def _form_matches(self, field: Mapping[str, Any], fields: tuple[Mapping[str, Any], ...]) -> bool:
        if field.get("kind") == "file":
            expected = field.get("files") or [Path(str(field.get("value") or "")).name]
            matches = [(form, path) for form in self._forms for path in set(field["ids"]) & form.files.keys()]
            if len(matches) != 1 or not all(expected):
                return False
            form, path = matches[0]
            files = form.files[path]
            return files == self._verified_files.get((form.identifier, path)) and [name for _, name in files] == expected
        expected = field.get("transport_value", field.get("value"))
        matches = [(form, path) for form in self._forms for path in set(field["ids"]) & form.values.keys()]
        if len(matches) != 1 or expected is None:
            return False
        form, path = matches[0]
        actual = form.values[path]
        if field.get("kind") == "location-autocomplete" and isinstance(actual, dict):
            return self._location_matches(actual, field.get("committed_display") or expected)
        if path in form.choices:
            return self._choice_matches(field, path, actual, form.choices[path], fields)
        if field.get("kind") == "button-choice" and isinstance(expected, str) and isinstance(actual, bool):
            answer = expected.strip().casefold()
            return answer in {"yes", "no"} and actual is (answer == "yes")
        return _same_value(actual, expected)

    def _location_matches(self, actual: dict[str, Any], display: Any) -> bool:
        return (isinstance(display, str) and set(actual) == {"text", "providerLocationId"}
                and isinstance(actual["providerLocationId"], str)
                and actual["text"] == display and self._locations.get(display) == {actual["providerLocationId"]})

    @property
    def awaiting_readback(self) -> bool:
        return not self._invalid and any(operation != _GEO for _, operation, _ in self._pending.values())

    def matches_fields(self, fields: tuple[Mapping[str, Any], ...]) -> bool:
        return (not self._invalid and not self.awaiting_readback and bool(self._forms) and bool(fields)
                and all(self._form_matches(field, fields) for field in fields))

    def matches(self, request: Any, fields: tuple[Mapping[str, Any], ...]) -> bool:
        """Check the browser's finalize request against the observed form, without sending it."""
        if self._accepted is not None:
            return False
        try:
            if not self.matches_fields(fields):
                return False
            operation, variables = self._operation(request) or ("", {})
            form, *surveys = self._forms
            expected: dict[str, Any] = {"jobPostingId": self.binding.posting_id}
            if operation == _SINGLE and not surveys:
                expected.update(formRenderIdentifier=form.identifier, formDefinitionIdentifier=form.definition,
                                actionIdentifier=form.action)
            elif operation == _MULTIPLE and surveys:
                expected.update(applicationFormRenderIdentifier=form.identifier,
                                applicationFormDefinitionIdentifier=form.definition,
                                applicationFormActionIdentifier=form.action,
                                surveyIdentifiers=[{"formRenderId": f.identifier, "actionIdentifier": f.action,
                                                    "sourceFormDefinitionId": f.definition} for f in surveys])
            else:
                return False
            if (set(variables) - {"organizationHostedJobsPageName"} - expected.keys() - _FINAL_OPTIONS
                    or any(key not in variables or not _same_value(variables[key], value)
                           for key, value in expected.items())
                    or variables.get("applicationRequestId") is not None
                    or not isinstance(variables.get("recaptchaToken"), str) or not variables["recaptchaToken"]):
                return False
            self._accepted = request
            return True
        except (AttributeError, KeyError, TypeError, ValueError):
            return False

    def is_confirmation(self, response: Any) -> bool:
        """Recognize the final response only for the request accepted by this tracker."""
        if self._accepted is None or response.request is not self._accepted:
            return False
        try:
            data = self._response_data(response)
            if len(self._forms) == 1:
                result = data["submitApplicationFormAction"]
                surveys = []
            else:
                result = data["submitMultipleFormsAction"]
                surveys = result["surveyFormResults"]
            messages = result.get("messages") or {}
            return (not messages.get("blockMessageForCandidateHtml") and len(surveys) == len(self._forms) - 1
                    and all(form["__typename"] == "FormSubmitSuccess"
                            for form in [result["applicationFormResult"], *surveys]))
        except Exception:
            return False
