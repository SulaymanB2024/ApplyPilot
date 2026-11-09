# SPDX-License-Identifier: AGPL-3.0-only
"""OneClick wire contracts with fictional applicant fields and no network."""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from applypilot.autopilot.smartrecruiters_submission import (
    publication_application_matches,
    publication_confirmation_matches,
    publication_from_listing,
    publication_payload_matches,
    publication_request_matches,
    publication_url,
)
from applypilot.platforms import resolve_platform

ORIGIN = "https://jobs.smartrecruiters.com"
LISTING = f"{ORIGIN}/Example/1001-fictional-job"
PUBLICATION = "a6f4c077-a7ac-4b8f-99d4-3756d1544f35"
WRONG_PUBLICATION = "b6f4c077-a7ac-4b8f-99d4-3756d1544f35"
FORM = f"{ORIGIN}/oneclick-ui/company/example/publication/{PUBLICATION}"
ENDPOINT = f"{ORIGIN}/oneclick-ui/api/company/example/publication/{PUBLICATION}/application"
BINDING = resolve_platform(LISTING)


class ListingPage:
    def __init__(self, values, url=LISTING):
        self.url = url
        self.values = values

    def locator(self, selector):
        assert selector == 'head meta[name="job-posting-id"]'
        return SimpleNamespace(evaluate_all=lambda _: self.values)


def test_listing_maps_exact_numeric_identity_to_publication_without_changing_posting():
    assert publication_from_listing(ListingPage([PUBLICATION]), BINDING) == PUBLICATION
    assert BINDING.identity == ("smartrecruiters", "example", "1001")
    assert publication_url(BINDING, PUBLICATION) == FORM + "?dcr_ci=example"
    assert publication_application_matches(BINDING, PUBLICATION, FORM + "?dcr_ci=Example")
    assert publication_confirmation_matches(BINDING, PUBLICATION, FORM + "/success?dcr_ci=example")
    assert publication_request_matches(BINDING, PUBLICATION, SimpleNamespace(url=ENDPOINT, method="POST"))


@pytest.mark.parametrize("url,values", [
    (LISTING.replace("1001", "1002"), [PUBLICATION]),
    (LISTING.replace("Example", "WrongCompany"), [PUBLICATION]),
    (LISTING + "?dcr_ci=other", [PUBLICATION]),
    (FORM, [PUBLICATION]),
    (LISTING, []),
    (LISTING, [PUBLICATION, PUBLICATION]),
    (LISTING, ["1001"]),
    (LISTING, [None]),
])
def test_listing_rejects_cross_job_cross_tenant_or_ambiguous_metadata(url, values):
    assert publication_from_listing(ListingPage(values, url), BINDING) is None


@pytest.mark.parametrize("method,url", [
    ("GET", ENDPOINT),
    ("POST", ENDPOINT.replace("/example/", "/other/")),
    ("POST", ENDPOINT.replace(PUBLICATION, WRONG_PUBLICATION)),
    ("POST", ENDPOINT + "s"),
    ("POST", ENDPOINT.replace("/api/", "/")),
    ("POST", ENDPOINT.replace("jobs.", "careers.")),
    ("POST", ENDPOINT.replace("/example/", "/%65xample/")),
    ("POST", ENDPOINT + "?dcr_ci=example&dcr_ci=example"),
    ("POST", ENDPOINT + "?dcr_ci=other"),
    ("POST", ENDPOINT + "?redirect=https://wrong.invalid"),
    ("POST", ENDPOINT + "#not-a-receipt"),
])
def test_request_holds_if_official_route_or_exact_identity_does_not_match(method, url):
    assert not publication_request_matches(BINDING, PUBLICATION, SimpleNamespace(url=url, method=method))


def test_confirmation_and_explicit_publication_url_remain_exact():
    direct = resolve_platform(FORM)
    assert publication_url(direct, PUBLICATION) == FORM + "?dcr_ci=example"
    assert publication_url(direct, WRONG_PUBLICATION) is None
    assert not publication_confirmation_matches(BINDING, PUBLICATION, FORM)
    assert not publication_confirmation_matches(BINDING, PUBLICATION, FORM.replace(PUBLICATION, WRONG_PUBLICATION) + "/success")
    assert not publication_confirmation_matches(BINDING, PUBLICATION, FORM + "/success?dcr_ci=other")


def _descriptor(kind, value, *ids, **evidence):
    return {"kind": kind, "value": value, "ids": list(ids), "smartrecruiters": evidence}


@pytest.fixture
def application():
    location = {"id": "city-17", "city": "Austin", "country": "United States", "countryCode": "US"}
    document = {"fileId": "stored-file-2", "fileName": "fictional.pdf", "attachmentType": "RESUME"}
    choices = [{"id": "option-yes", "label": "Yes"}, {"id": "option-no", "label": "No"}]
    fields = (
        _descriptor("text", "Morgan", "first-name-input"),
        _descriptor("text", "Fixture", "last-name-input"),
        _descriptor("email", "morgan@example.test", "email-input"),
        _descriptor("email", "morgan@example.test", "confirm-email-input"),
        _descriptor("url", "https://www.linkedin.com/in/morgan", "linkedin-input"),
        _descriptor("tel", "+1 (555) 123-0123", key="phoneNumber"),
        _descriptor("combobox", "Austin, United States", key="location", displayed="Austin, United States", location=location),
        _descriptor("file", "/fictional/fictional.pdf", key="resume", file=document),
        _descriptor("radio", "Yes", questionId="q-17", fieldId="value", choices=choices),
        _descriptor("textarea", "Exact response", questionId="q-18", fieldId="free_text"),
        _descriptor("checkbox", True, questionId="q-19", fieldId="confirm", checkbox=True),
        _descriptor("checkbox", True, consentScope="SMART_RECRUIT"),
    )
    payload = {
        "profile": {
            "firstName": "Morgan", "lastName": "Fixture", "email": "morgan@example.test",
            "phoneNumber": "+1 555 123 0123", "location": deepcopy(location), "resume": deepcopy(document),
            "web": {"facebook": "", "linkedIn": "https://www.linkedin.com/in/morgan", "twitter": "", "website": ""},
            "education": [], "experience": [], "attachments": [],
        },
        "metadata": {"internalApplication": False},
        "messageToEmployer": None,
        "answers": [
            {"questionId": "q-17", "records": [{"fields": [{"id": "value", "values": ["option-yes"]}]}]},
            {"questionId": "q-18", "records": [{"fields": [{"id": "free_text", "values": ["Exact response"]}]}]},
            {"questionId": "blank-optional", "records": [{"fields": [{"id": "value", "values": []}]}]},
            {"questionId": "q-19", "records": [{"fields": [{"id": "confirm", "values": ["1"]}]}]},
        ],
        "consent": True,
        "consentDecision": {"changingConsentAvailable": False, "confirmedByScope": {"SMART_RECRUIT": True}},
    }
    return fields, payload


def test_application_matches_owned_profile_options_text_committed_location_and_uploaded_file(application):
    assert publication_payload_matches(*application)


@pytest.mark.parametrize("update", [
    lambda body: body["profile"].update(email="wrong@example.test"),
    lambda body: body["profile"].update(avatar={"fileId": "extra"}),
    lambda body: body["profile"]["web"].update(website="https://unverified.example.test"),
    lambda body: body["profile"]["location"].update(id="same-label-different-city"),
    lambda body: body["profile"]["resume"].update(fileId="same-name-different-file"),
    lambda body: body["profile"]["resume"].update(fileName="wrong.pdf"),
    lambda body: body["answers"][0].update(questionId="other-question"),
    lambda body: body["answers"][0]["records"][0]["fields"][0].update(id="other-field"),
    lambda body: body["answers"][0]["records"][0]["fields"][0].update(values=["Yes"]),
    lambda body: body["answers"][1]["records"][0]["fields"][0].update(values=["Exact response "]),
    lambda body: body["answers"][2]["records"][0]["fields"][0].update(values=["unaudited"]),
    lambda body: body["answers"].append(deepcopy(body["answers"][0])),
    lambda body: body["metadata"].update(publicationId=WRONG_PUBLICATION),
    lambda body: body["consentDecision"]["confirmedByScope"].update(SMART_CRM=True),
    lambda body: body.update(messageToEmployer="Unaudited note"),
])
def test_application_rejects_changed_or_unverified_values(application, update):
    fields, payload = application
    update(payload)
    assert not publication_payload_matches(fields, payload)
