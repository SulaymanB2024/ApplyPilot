# SPDX-License-Identifier: AGPL-3.0-only
"""Ashby confirms its staged form by reference, without resending its fields."""
import json
from types import SimpleNamespace

import pytest

from applypilot.autopilot.ashby_submission import AshbySubmissionEvidence
from applypilot.platforms import resolve_platform

POSTING = "3c479eb4-9757-464c-bc28-7166ce7dfc20"
URL = f"https://jobs.ashbyhq.com/Example%20Org/{POSTING}/application"
TENANT = "Example Org"
FRAME = SimpleNamespace(url=URL)
NAME = {"ids": ["_systemfield_name"], "kind": "text", "value": "Pat Example"}
RESUME = {"ids": ["_systemfield_resume"], "kind": "file", "files": ["Resume.pdf"]}
_SINGLE = "ApiSubmitSingleApplicationFormAction"
_MULTIPLE = "ApiSubmitMultipleFormsAction"


def _request(operation, root, variables, *, tenant=TENANT, frame_url=URL):
    keyword = "query" if operation in {"ApiJobPosting", "ApiAutocompleteGeoLocation"} else "mutation"
    variables = {"organizationHostedJobsPageName": tenant, **variables} if tenant else variables
    declaration = ', '.join(f'${key}: String' for key in variables)
    bindings = ', '.join(f'{key}: ${key}' for key in variables)
    return SimpleNamespace(
        url=f"https://jobs.ashbyhq.com/api/non-user-graphql?op={operation}",
        method="POST",
        frame=FRAME if frame_url == URL else SimpleNamespace(url=frame_url),
        headers={"content-type": "application/json"},
        post_data=json.dumps({
            "operationName": operation,
            "query": f"{keyword} {operation}({declaration}) {{ {root}({bindings}) {{ __typename }} }}",
            "variables": variables,
        }),
    )


def _form(form_id="render-a", *, name=None, resume=None):
    entries = [
        {"id": "entry-name", "field": {"path": "_systemfield_name"},
         "fieldValue": None if name is None else {"__typename": "JSONBox", "value": name}},
        {"id": "entry-resume", "field": {"path": "_systemfield_resume"}, "fieldValue": resume},
    ]
    return {
        "id": form_id, "sourceFormDefinitionId": "definition-a", "formControls": [{"identifier": "action-a"}],
        "sections": [{"fieldEntries": entries}], "errorMessages": [], "formErrors": [],
    }


def _response(request, key, data, status=200):
    return SimpleNamespace(request=request, status=status, json=lambda: {"data": {key: data}})


def _send(evidence, request, key, data, status=200):
    evidence.observe_request(request)
    evidence.observe(_response(request, key, data, status))


def _initialized(*, surveys=()):
    evidence = AshbySubmissionEvidence(resolve_platform(URL))
    request = _request("ApiJobPosting", "jobPosting", {"jobPostingId": POSTING})
    _send(evidence, request, "jobPosting", {"id": POSTING, "applicationForm": _form(), "surveyForms": surveys})
    return evidence


def _name_save(*, value=NAME["value"]):
    return _request("ApiSetFormValue", "setFormValue", {
        "formRenderIdentifier": "render-a", "formDefinitionIdentifier": "definition-a",
        "path": "_systemfield_name", "value": value,
    })


def _final(**changes):
    return _request(_SINGLE, "submitApplicationFormAction: submitSingleApplicationFormAction", {
        "jobPostingId": POSTING, "formRenderIdentifier": "render-a", "formDefinitionIdentifier": "definition-a",
        "actionIdentifier": "action-a", "recaptchaToken": "browser-fixture", **changes,
    })


def test_valid_staged_text_and_receipt_require_the_accepted_request():
    evidence = _initialized()
    submit = _final()
    assert not evidence.matches(submit, (NAME,))
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    assert evidence.matches(submit, (NAME,))
    result = {"applicationFormResult": {"__typename": "FormSubmitSuccess"}, "messages": None}
    assert evidence.is_confirmation(_response(submit, "submitApplicationFormAction", result))
    assert not evidence.is_confirmation(_response(_final(), "submitApplicationFormAction", result))
    assert not evidence.is_confirmation(_response(submit, "submitApplicationFormAction", {
        "applicationFormResult": {"__typename": "FormRender"},
    }))
    assert not evidence.matches(_final(), (NAME,))


@pytest.mark.parametrize("changed", [
    {"jobPostingId": "other"}, {"formRenderIdentifier": "render-b"}, {"formDefinitionIdentifier": None},
    {"actionIdentifier": "action-b"}, {"applicationRequestId": "unbound-link"}, {"recaptchaToken": ""},
])
def test_final_requires_exact_posting_and_active_render(changed):
    evidence = _initialized()
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    assert not evidence.matches(_final(**changed), (NAME,))


@pytest.mark.parametrize('tamper', ['rebind', 'second_mutation'])
def test_final_cannot_rebind_approved_variables_or_include_another_mutation(tamper):
    evidence = _initialized()
    _send(evidence, _name_save(), 'setFormValue', _form(name=NAME['value']))
    request = _final()
    body = json.loads(request.post_data)
    if tamper == 'rebind':
        body['query'] = body['query'].replace('jobPostingId: $jobPostingId', 'jobPostingId: $formRenderIdentifier')
    else:
        body['query'] = body['query'][:-1] + ' second: submitSingleApplicationFormAction { __typename } }'
    request.post_data = json.dumps(body)
    assert not evidence.matches(request, (NAME,))


def test_in_flight_failed_and_overlapping_saves_cannot_use_old_readback():
    evidence = _initialized()
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    first = _name_save(value="Replacement")
    evidence.observe_request(first)
    assert not evidence.matches(_final(), (NAME,))
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    evidence.observe(_response(first, "setFormValue", _form(name="Replacement")))
    assert not evidence.matches(_final(), (NAME,))
    evidence = _initialized()
    _send(evidence, _name_save(), "setFormValue", _form(name="Other"))
    assert not evidence.matches(_final(), (NAME,))


def test_readback_reentrancy_commits_the_posting_before_its_save():
    evidence = AshbySubmissionEvidence(resolve_platform(URL))
    posting = _request('ApiJobPosting', 'jobPosting', {'jobPostingId': POSTING})
    save = _name_save()
    evidence.observe_request(posting)
    response = _response(posting, 'jobPosting', {'id': POSTING, 'applicationForm': _form(), 'surveyForms': []})
    body = response.json()

    def read():
        _send(evidence, save, 'setFormValue', _form(name=NAME['value']))
        assert not evidence.matches_fields((NAME,))
        return body

    response.json = read
    evidence.observe(response)
    assert evidence.matches_fields((NAME,))


def test_file_requires_exact_staged_path_handle_and_returned_filename():
    evidence = _initialized()
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    upload = _request("ApiCreateFileUploadHandle", "fileUploadHandle: createFileUploadHandle", {
        "fileUploadContext": "NonUserFormEngine", "filename": "Resume.pdf",
        "contentType": "application/pdf", "contentLength": 123,
    })
    _send(evidence, upload, "fileUploadHandle", {"handle": "handle-1"})
    stage = _request("ApiSetFormValueToFile", "setFormValueToFile", {
        "formRenderIdentifier": "render-a", "formDefinitionIdentifier": "definition-a",
        "path": "_systemfield_resume", "fileHandle": "handle-1",
    })
    file = {"__typename": "File", "id": "file-1", "filename": "Resume.pdf"}
    _send(evidence, stage, "setFormValueToFile", _form(name=NAME["value"], resume=file))
    assert not evidence.matches(_final(), (NAME, {**RESUME, "files": ["Different.pdf"]}))
    assert evidence.matches(_final(), (NAME, RESUME))


def test_multiple_forms_must_have_bound_survey_and_provider_success():
    survey = _form("render-b")
    survey["sections"] = [{"fieldEntries": [{
        "id": "entry-consent", "field": {"path": "survey-consent"},
        "fieldValue": {"__typename": "JSONBox", "value": False},
    }]}]
    evidence = _initialized(surveys=[survey])
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    fields = (NAME, {"ids": ["survey-consent"], "kind": "radio", "value": "No", "transport_value": False})
    assert not evidence.matches(_final(), fields)
    submit = _request(_MULTIPLE, "submitMultipleFormsAction", {
        "jobPostingId": POSTING, "applicationFormRenderIdentifier": "render-a",
        "applicationFormDefinitionIdentifier": "definition-a", "applicationFormActionIdentifier": "action-a",
        "surveyIdentifiers": [{"formRenderId": "render-b", "actionIdentifier": "action-a",
                               "sourceFormDefinitionId": "definition-a"}],
        "recaptchaToken": "browser-fixture",
    })
    assert evidence.matches(submit, fields)
    result = {"applicationFormResult": {"__typename": "FormSubmitSuccess"},
              "surveyFormResults": [{"__typename": "FormSubmitSuccess"}]}
    assert evidence.is_confirmation(_response(submit, "submitMultipleFormsAction", result))
    assert not evidence.is_confirmation(_response(submit, "submitMultipleFormsAction",
                                                  {**result, "surveyFormResults": []}))


def test_wrong_tenant_and_frame_do_not_establish_staged_evidence():
    evidence = AshbySubmissionEvidence(resolve_platform(URL))
    posting = _request("ApiJobPosting", "jobPosting", {"jobPostingId": POSTING}, tenant="Other Org")
    _send(evidence, posting, "jobPosting", {"id": POSTING, "applicationForm": _form(), "surveyForms": []})
    _send(evidence, _name_save(), "setFormValue", _form(name=NAME["value"]))
    assert not evidence.matches(_final(), (NAME,))
    evidence = _initialized()
    wrong_frame = _name_save()
    wrong_frame.frame = SimpleNamespace(url=URL)
    _send(evidence, wrong_frame, "setFormValue", _form(name=NAME["value"]))
    assert not evidence.matches(_final(), (NAME,))


def test_location_requires_provider_suggestion_and_exact_committed_display():
    evidence = _initialized()
    lookup = _request("ApiAutocompleteGeoLocation", "result: autocompleteGeoLocation",
                      {"text": "Austin", "locationTypes": ["City"]}, tenant=None)
    name = "Austin, Texas, United States"
    staged = {"text": name, "providerLocationId": "provider-austin"}
    form = _form()
    form["sections"][0]["fieldEntries"].append({
        "id": "entry-location", "field": {"path": "_systemfield_location", "type": "Location"},
        "fieldValue": {"__typename": "JSONBox", "value": staged},
    })
    save = _request("ApiSetFormValue", "setFormValue", {
        "formRenderIdentifier": "render-a", "formDefinitionIdentifier": "definition-a",
        "path": "_systemfield_location", "value": staged,
    })
    field = {"ids": ["_systemfield_location"], "kind": "location-autocomplete", "value": "Austin, TX",
             "committed_display": name}
    _send(evidence, save, "setFormValue", form)
    assert not evidence.matches(_final(), (field,))
    evidence = _initialized()
    _send(evidence, lookup, "result", {"suggestions": [{"name": name,
                                                      "geoLocationPath": [{"providerLocationId": "provider-austin"}]}]})
    _send(evidence, save, "setFormValue", form)
    assert not evidence.matches(_final(), ({**field, "committed_display": "Houston, Texas, United States"},))
    assert evidence.matches(_final(), (field,))


def test_provider_choice_labels_and_exact_group_selection():
    evidence = _initialized()
    form = _form()
    options = [{"label": "Boston", "value": "opaque-boston"}, {"label": "Seattle", "value": "opaque-seattle"}]
    form["sections"][0]["fieldEntries"].append({
        "id": "entry-city", "field": {"path": "office", "selectableValues": options},
        "fieldValue": {"__typename": "JSONBox", "value": ["opaque-seattle"]},
    })
    save = _request("ApiSetFormValue", "setFormValue", {
        "formRenderIdentifier": "render-a", "formDefinitionIdentifier": "definition-a",
        "path": "office", "value": ["opaque-seattle"],
    })
    _send(evidence, save, "setFormValue", form)
    boston = {"ids": ["office", "entry-city-labeled-checkbox-0"], "kind": "checkbox", "value": False}
    seattle = {"ids": ["office", "entry-city-labeled-checkbox-1"], "kind": "checkbox", "value": True}
    assert not evidence.matches(_final(), ({**boston, "value": True}, seattle))
    assert evidence.matches(_final(), (boston, seattle))
