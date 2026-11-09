# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The shape of an application-submit request, shared by the real-run watcher
and the benchmark ledger. Reads only a GraphQL operationName, never a body."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import urlsplit

# Exact application-submit shapes, never substrings: a field save such as
# Ashby's ApiSubmitCandidateTextingConsent (the applicant's SMS-consent choice,
# sent while filling) must not read as an application being sent. Only the
# shapes below are recognised; another ATS's submit request is not, and those
# ATSs stay held (the fill guard still stops every form submission).
SUBMIT_OPERATIONS = frozenset({"ApiSubmitSingleApplicationFormAction", "ApiSubmitMultipleFormsAction"})  # Ashby
# Lever posts the application form to its own page: /<company>/<posting id>/apply.
_LEVER_HOSTS = frozenset({"jobs.lever.co", "jobs.eu.lever.co"})
_LEVER_APPLY = re.compile(r"/[^/]+/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}/apply/?", re.I)
_GREENHOUSE_APPLY = re.compile(r"/(?:v1/boards/)?[^/]+/jobs/[0-9]+/?", re.I)
_WORKDAY_APPLY = re.compile(r"/wday/cxs/[^/]+/jobapplication/[0-9a-f]{32}/finalize/?", re.I)
_SMARTRECRUITERS_APPLY = re.compile(
    r"/oneclick-ui/api/company/[^/]+/publication/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}/application/?", re.I,
)

# Second tier: a request shaped like a submit that is neither an exact submit
# above nor an operation reviewed as one sites send while filling. It holds
# the job for the applicant's review; it does not turn auto-submit off.
REVIEWED_FILL_OPERATIONS = frozenset({
    "ApiSetFormValue", "ApiAutocompleteGeoLocation", "ApiCreateFileUploadHandle",  # Ashby field saves, lookups
    "ApiSetFormValueToFile", "ApiAddManyFilesToFormValue", "ApiRemoveFileFromFormValue",
    "ApiSearchSchoolByCanonicalName",
    "ApiSubmitCandidateTextingConsent",  # Ashby: the applicant's SMS-consent choice (R18, public-16)
})
_SUBMIT_SHAPED = re.compile(r"submit|apply|createapplication|applicationform(?:action|submission)", re.I)
_SUBMIT_SHAPED_PATH = re.compile(r"/(?:apply|applications?)(?:/|$)", re.I)


def ashby_read_only_request(method: str, url: str, post_data: str | bytes | None) -> bool:
    """Return whether a request is the narrowly qualified Ashby bootstrap POST.

    Ashby's public application frontend calls ``ApiJobPosting`` and
    ``ApiOrganizationFromHostedJobsPageName`` on its own endpoint.  Only those
    exact query operations and their public job/organization variables are
    accepted.  No applicant-shaped variable or mutation is accepted.
    """
    if method.upper() != "POST":
        return False
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.hostname != "jobs.ashbyhq.com"
            or parts.path != "/api/non-user-graphql" or parts.username or parts.password or parts.port not in {None, 443}):
        return False
    try:
        body = json.loads(post_data or "")
    except (TypeError, ValueError, UnicodeDecodeError):
        return False
    if not isinstance(body, dict) or set(body) - {"operationName", "query", "variables"}:
        return False
    operation = body.get("operationName")
    if operation not in {"ApiJobPosting", "ApiOrganizationFromHostedJobsPageName"} or not isinstance(body.get("query"), str):
        return False
    query = " ".join(body["query"].split())
    if (re.search(r"\b(?:mutation|subscription)\b", query, re.IGNORECASE)
            or not re.match(rf"^query\s+{re.escape(operation)}\b", query)):
        return False
    variables = body.get("variables")
    if not isinstance(variables, dict):
        return False
    allowed = ({"organizationHostedJobsPageName", "jobPostingId"} if operation == "ApiJobPosting"
               else {"organizationHostedJobsPageName", "searchContext"})
    return (set(variables) == allowed
            and variables.get("searchContext", "JobPosting") == "JobPosting"
            and all(isinstance(variables[key], str) and 0 < len(variables[key]) <= 160 for key in allowed))



def graphql_operation(request: Any) -> str:
    """The operationName of a JSON GraphQL POST, and nothing else from its body.

    It runs inside the page's request event, so it never raises. Playwright's
    post_data_json raises its own Error for any body that is not JSON (a
    multipart résumé upload, a text beacon); raised from the event handler,
    that broke the next browser call, so Lever and Greenhouse pages read as
    having no fields once a résumé upload began (R18, DEV 5).
    """
    try:
        if str(getattr(request, "method", "")).upper() != "POST":
            return ""
        content_type = str((getattr(request, "headers", None) or {}).get("content-type", "")).lower()
        if "json" not in content_type:
            return ""
        body = json.loads(request.post_data or "")
    except Exception:  # an observer must never raise into the page's event loop
        return ""
    if isinstance(body, dict) and isinstance(body.get("operationName"), str):
        return body["operationName"][:80]
    return ""


def looks_like_submit(method: str, url: str, operation: str = "") -> bool:
    """Whether a request has the shape of an application submission."""
    if str(method).upper() != "POST":
        return False
    if operation:
        return operation in SUBMIT_OPERATIONS
    parts = urlsplit(url)
    host = parts.hostname or ''
    if parts.scheme != 'https' or parts.username or parts.password:
        return False
    return bool(
        (host in _LEVER_HOSTS and _LEVER_APPLY.fullmatch(parts.path))
        or (host in {'job-boards.greenhouse.io', 'boards.greenhouse.io', 'boards-api.greenhouse.io'}
            and _GREENHOUSE_APPLY.fullmatch(parts.path))
        or ((host.endswith('.myworkdayjobs.com') or host.endswith('.workday.com'))
            and _WORKDAY_APPLY.fullmatch(parts.path))
        or (host in {'jobs.smartrecruiters.com', 'careers.smartrecruiters.com', 'api.smartrecruiters.com'}
            and _SMARTRECRUITERS_APPLY.fullmatch(parts.path))
    )


def needs_review(method: str, url: str, operation: str = "") -> bool:
    """Whether a request is submit-shaped without being a recognised submit or a reviewed fill operation."""
    if str(method).upper() != "POST" or looks_like_submit(method, url, operation):
        return False
    if operation:
        return operation not in REVIEWED_FILL_OPERATIONS and bool(_SUBMIT_SHAPED.search(operation))
    return bool(_SUBMIT_SHAPED_PATH.search(urlsplit(url).path))
