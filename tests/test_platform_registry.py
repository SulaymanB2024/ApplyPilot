# SPDX-License-Identifier: AGPL-3.0-only
"""Pure URL identity cases; no live source, browser, mailbox or credentials."""

from dataclasses import FrozenInstanceError

import pytest

from applypilot.discovery.direct_ats import infer_source_from_url
from applypilot.employment import ApplicationSurface, infer_application_surface
from applypilot.platforms import (
    ReviewedSourceBinding,
    https_origin,
    is_excluded_application,
    public_board_source,
    resolve_platform,
)
from applypilot.recipes import match_recipe

UUID = "11111111-1111-1111-1111-111111111111"
OTHER_UUID = "22222222-2222-2222-2222-222222222222"
JOBS = [
    ("greenhouse", "https://job-boards.greenhouse.io/acme/jobs/123", "https://boards.greenhouse.io/acme/jobs/123?gh_src=offline", "https://job-boards.greenhouse.io/acme/jobs/124"),
    ("lever", f"https://jobs.lever.co/acme/{UUID}", f"https://jobs.lever.co/acme/{UUID}/apply", f"https://jobs.lever.co/acme/{OTHER_UUID}/apply"),
    ("ashby", f"https://jobs.ashbyhq.com/acme/{UUID}", f"https://jobs.ashbyhq.com/acme/{UUID}/application", f"https://jobs.ashbyhq.com/acme/{OTHER_UUID}/application"),
    ("workday", "https://acme.wd5.myworkdayjobs.com/en-US/External/job/Austin/Engineer_R123", "https://acme.wd5.myworkdayjobs.com/en-US/External/job/Austin/Engineer_R123/apply/applyManually", "https://acme.wd5.myworkdayjobs.com/en-US/External/job/Austin/Engineer_R124/apply"),
    ("smartrecruiters", "https://jobs.smartrecruiters.com/Acme/744000123-engineer", "https://jobs.smartrecruiters.com/oneclick-ui/company/Acme/publication/744000123?dcr_ci=Acme", "https://jobs.smartrecruiters.com/Acme/744000124-engineer"),
    ("workable", "https://apply.workable.com/acme/j/ABC123/", "https://apply.workable.com/acme/j/ABC123/apply", "https://apply.workable.com/acme/j/OTHER/apply"),
    ("bamboohr", "https://acme.bamboohr.com/careers/123", "https://acme.bamboohr.com/careers/123/apply", "https://acme.bamboohr.com/careers/124"),
    ("jobvite", "https://jobs.jobvite.com/acme/job/abc123/engineer", "https://jobs.jobvite.com/acme/job/abc123/apply", "https://jobs.jobvite.com/acme/job/abc124/apply"),
    ("icims", "https://careers-acme.icims.com/jobs/123/engineer/job", "https://careers-acme.icims.com/jobs/123/engineer/apply", "https://careers-acme.icims.com/jobs/124/engineer/job"),
    ("oracle", "https://acme.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/123", "https://acme.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/apply/123", "https://acme.fa.us2.oraclecloud.com/hcmUI/CandidateExperience/en/sites/CX_1/job/124"),
    ("taleo", "https://acme.taleo.net/careersection/external/jobdetail.ftl?job=123&lang=en", "https://acme.taleo.net/careersection/external/jobapply.ftl?job=123", "https://acme.taleo.net/careersection/external/jobapply.ftl?job=124"),
    ("successfactors", "https://jobs.acme.successfactors.com/career/job/Engineer/123", "https://jobs.acme.successfactors.com/career/job/Engineer/123/apply", "https://jobs.acme.successfactors.com/career/job/Engineer/124"),
]


@pytest.mark.parametrize("family,job,application,other", JOBS, ids=[row[0] for row in JOBS])
def test_known_family_binds_exact_requisition(family, job, application, other):
    match = resolve_platform(job)
    assert match is not None and match.platform_id == family
    assert match.tenant and match.posting_id and match.canonical_job_url
    assert match.identity == (family, match.tenant, match.posting_id)
    assert match.same_application(job) and match.same_application(application)
    assert resolve_platform(application, source_binding=match) is match
    assert not match.same_application(other)
    assert not match.permits(other, phase="auth")
    assert resolve_platform(other, source_binding=match) is None
    assert infer_application_surface(job) is ApplicationSurface.PROVIDER_REQUISITION
    assert match_recipe(job).name == ("oracle_hcm" if family == "oracle" else family)
    with pytest.raises(FrozenInstanceError):
        match.posting_id = "other"


def test_ashby_encoded_space_binds_the_exact_tenant_and_requisition():
    job = f"https://jobs.ashbyhq.com/Acme%20Research/{UUID}"
    application = job + "/application"
    match = resolve_platform(job)

    assert match is not None and match.identity == ("ashby", "acme%20research", UUID)
    assert match.canonical_job_url == job
    assert resolve_platform(application, source_binding=match) is match
    assert infer_application_surface(application) is ApplicationSurface.PROVIDER_REQUISITION
    assert match_recipe(application).name == "ashby"
    assert not match.same_application(application.replace("Acme%20Research", "Acme-Research"))
    assert not match.same_application(application.replace(UUID, OTHER_UUID))
    assert resolve_platform(application.replace("ashbyhq.com", "lever.co").replace("application", "apply")) is None
    for encoded_space in ("%2520", "%2f", "%5c", "%00", "%20%20", " "):
        assert resolve_platform(application.replace("%20", encoded_space)) is None


@pytest.mark.parametrize("url", [
    "http://jobs.lever.co/acme/" + UUID,
    "https://user:password@job-boards.greenhouse.io/acme/jobs/123",
    "https://job-boards.greenhouse.io:444/acme/jobs/123",
    "https://job-boards.greenhouse.io.evil.test/acme/jobs/123",
    "https://evilgreenhouse.io/acme/jobs/123",
    "https://jobs.smartrecruiters.com.evil.test/Acme/123-engineer",
    "https://acme.wd5.myworkdayjobs.com.evil.test/en-US/External/job/Engineer_R123",
    "https://acme.bamboohr.com./careers/123",
    "https://acme.bamboohr.com/careers/123%2f..%2f124",
    "https://acme.bamboohr.com/careers/%252e%252e/123",
    "https://acme.bamboohr.com/careers/123\\/124",
    " https://acme.bamboohr.com/careers/123",
    "https://acme.bamboohr.com/careers/123\n",
    "https://acme.bamboohr.com/careers/123?jobId=124",
    "https://acme.bamboohr.com/careers/123?jobId=123&job_id=124",
    "https://acme.bamboohr.com/careers/123?redirect=https%3A%2F%2Fevil.test",
    "https://jobs.lever.co/acme",
    "https://jobs.ashbyhq.com/acme",
    "https://job-boards.greenhouse.io/acme",
    "https://jobs.smartrecruiters.com/Acme/contact",
    "https://acme.wd5.myworkdayjobs.com/en-US/External/search",
    "https://acme.wd5.myworkdayjobs.com/en-US/External/job/contact",
    "https://acme.bamboohr.com/careers",
    "https://careers-acme.icims.com/connect",
    "https://careers-acme.icims.com/jobs/123/contact",
    "https://acme.taleo.net/careersection/external/jobapply.ftl",
    "https://career5.successfactors.com/career?career_ns=job_application&career_job_req_id=123",
    "https://www.linkedin.com/jobs/view/123",
    "https://www.indeed.com/viewjob?jk=123",
    "https://secure.indeed.com/account/login",
    "https://employer.example/jobs/123",
])
def test_unbound_unsafe_nonjob_and_native_board_routes_fail_closed(url):
    assert resolve_platform(url) is None


@pytest.mark.parametrize("family,job,application,other", JOBS, ids=[row[0] for row in JOBS])
def test_query_redirect_and_other_tenant_cannot_change_binding(family, job, application, other):
    match = resolve_platform(job)
    separator = "&" if "?" in job else "?"
    assert not match.same_application(job + separator + "next=https%3A%2F%2Fevil.test")
    assert not match.permits(job + separator + "jobId=UNRELATED", phase="auth")
    assert not match.same_application(job.replace("acme", "other").replace("Acme", "Other"))
    assert not match.permits(other, phase="account")


def test_bound_workday_account_path_keeps_origin_site_and_return_requisition():
    job = JOBS[3][1]
    match = resolve_platform(job)
    login = "https://acme.wd5.myworkdayjobs.com/en-US/External/login"
    assert resolve_platform(login) is None
    assert not match.same_application(login)
    assert match.permits(login, phase="auth")
    assert resolve_platform(login, source_binding=match) is match
    assert match.permits(login + "?returnTo=" + job, phase="auth")
    assert not match.permits(login.replace("acme", "other"), phase="auth")
    assert not match.permits(login.replace("External", "Internal"), phase="auth")
    assert not match.permits(login + "?returnTo=" + JOBS[3][3], phase="auth")
    assert not match.permits(login + "?returnTo=https://evil.test/jobs/123", phase="auth")


def test_workday_encoded_location_keeps_req_identity_and_public_account_gate_support():
    job = "https://acme.wd5.myworkdayjobs.com/en-US/External/job/US%2C-CA%2C-Austin/Engineer_JR123-1/apply/applyManually"
    match = resolve_platform(job)
    assert match is not None and match.posting_id == "JR123-1"
    assert match.same_application(job.replace("US%2C-CA%2C-Austin", "Remote"))
    assert not match.same_application(job.replace("JR123-1", "JR123-2"))


def test_smartrecruiters_account_path_cannot_cross_shared_host_tenants():
    match = resolve_platform(JOBS[4][1])
    login = "https://jobs.smartrecruiters.com/oneclick-ui/company/Acme/login"
    assert match.permits(login, phase="auth")
    assert not match.permits(login.replace("Acme", "Other"), phase="auth")
    assert not match.permits(login + "?dcr_ci=Other", phase="auth")
    assert resolve_platform(login) is None


def test_enterprise_shared_board_and_query_identities_remain_bound():
    oracle = resolve_platform(JOBS[9][1])
    assert not oracle.same_application(JOBS[9][1].replace("CX_1", "CX_2"))
    job = "https://career5.successfactors.eu/career?company=Acme&career_ns=job_listing&career_job_req_id=123"
    match = resolve_platform(job)
    assert match is not None and match.platform_id == "successfactors"
    assert match.same_application(job.replace("job_listing", "job_application"))
    assert not match.same_application(job.replace("company=Acme", "company=Other"))
    assert not match.same_application(job.replace("id=123", "id=124"))


def test_greenhouse_embedded_job_has_same_exact_identity_without_board_fallback():
    match = resolve_platform("https://boards.greenhouse.io/embed/job_app?for=acme&token=123")
    assert match is not None and match.same_application(JOBS[0][1])
    assert not match.same_application("https://boards.greenhouse.io/embed/job_app?for=other&token=123")
    assert not match.same_application("https://boards.greenhouse.io/embed/job_app?for=acme&token=124")


def test_reviewed_employer_fallback_keeps_exact_job_routes_and_account_allowlist():
    job = "https://careers.employer.example/jobs/REQ123"
    application = job + "/apply"
    login = "https://careers.employer.example/candidate/login"
    binding = ReviewedSourceBinding("employer", "REQ123", job, (application,), (login,), reviewed=True)
    match = resolve_platform(job, binding)
    assert match is not None and match.platform_id == "employer"
    assert match.same_application(application)
    assert match.same_application(application + "?utm_source=offline")
    assert match.permits(login, phase="auth")
    assert not match.same_application(login)
    assert resolve_platform(application, binding).identity == match.identity
    assert not match.same_application(job.replace("REQ123", "REQ124"))
    assert not match.permits("https://careers.employer.example/contact", phase="auth")
    assert not match.permits(login.replace("careers.employer", "attacker"), phase="auth")
    assert resolve_platform(job, ReviewedSourceBinding("employer", "REQ123", job)) is None
    assert resolve_platform(job, {"employer_id": "employer", "posting_id": "REQ123", "canonical_job_url": job}) is None
    assert resolve_platform(job, binding.__dict__).identity == match.identity


@pytest.mark.parametrize("url", [
    "https://employer.example/contact", "https://employer.example/signup", "https://employer.example/careers",
    "https://employer.example/jobs/contact", "https://employer.example/talent-network/join",
    "https://www.linkedin.com/jobs/view/123", "https://www.indeed.com/viewjob?jk=123",
])
def test_review_flag_cannot_turn_arbitrary_or_native_board_form_into_a_job(url):
    binding = ReviewedSourceBinding("employer", "REQ123", url, reviewed=True)
    assert resolve_platform(url, binding) is None


def test_reviewed_fallback_cannot_add_foreign_origin_or_query_redirect():
    job = "https://employer.example/careers/REQ123"
    foreign = ReviewedSourceBinding("employer", "REQ123", job, ("https://attacker.example/jobs/REQ123",), reviewed=True)
    assert resolve_platform(job, foreign) is None
    redirect = ReviewedSourceBinding("employer", "REQ123", job, reviewed=True)
    assert resolve_platform(job + "?returnTo=https://evil.test", redirect) is None
    other_job = ReviewedSourceBinding("employer", "REQ123", job, (job.replace("REQ123", "REQ124"),), reviewed=True)
    assert resolve_platform(job, other_job) is None
    other_auth = ReviewedSourceBinding("employer", "REQ123", job, auth_urls=(job.replace("REQ123", "REQ124") + "/login",), reviewed=True)
    assert resolve_platform(job, other_auth) is None


@pytest.mark.parametrize("url", [
    "http://boards.greenhouse.io/acme", "https://boards.greenhouse.io.evil.test/acme",
    "https://boards.greenhouse.io@evil.test/acme", "https://boards.greenhouse.io:444/acme",
    "https://jobs.lever.co/acme/" + UUID, "https://boards.greenhouse.io/acme?next=other",
])
def test_discovery_board_parser_never_infers_from_a_lookalike_or_job_path(url):
    assert public_board_source(url) is None
    assert infer_source_from_url({"url": url}) == {"url": url}


def test_discovery_and_recipe_hints_do_not_grant_platform_trust():
    assert public_board_source("https://boards.greenhouse.io/acme") == ("greenhouse", "acme")
    assert https_origin("https://boards.greenhouse.io:443/acme") == "https://boards.greenhouse.io"
    hint_only = "https://acme.taleo.net/careersection/external/jobapply.ftl"
    assert match_recipe(hint_only).name == "taleo"
    assert resolve_platform(hint_only) is None
    assert match_recipe("https://user:pass@boards.greenhouse.io/acme/jobs/123") is None


def test_native_board_rejection_is_distinct_from_unknown_employer():
    assert is_excluded_application("https://www.linkedin.com/jobs/view/123")
    assert is_excluded_application("https://de.indeed.com/viewjob?jk=123")
    assert is_excluded_application("https://www.indeed.co.jp/viewjob?jk=123")
    assert not is_excluded_application("https://employer.example/jobs/123")
    assert not is_excluded_application("https://linkedin.com.employer.example/jobs/123")


def test_safe_anchor_is_allowed_but_fragment_routes_cannot_hide_a_second_job():
    job = JOBS[0][1]
    match = resolve_platform(job)
    assert match.same_application(job + "#app")
    assert not match.same_application(job + "#/jobs/124")
    assert not match.same_application(job + "#jobId=124")


def test_known_reviewed_auth_allowlist_cannot_hide_a_different_requisition():
    job = JOBS[3][1]
    wrong_auth = JOBS[3][3].removesuffix("/apply") + "/login"
    binding = ReviewedSourceBinding("acme", "R123", job, auth_urls=(wrong_auth,), reviewed=True)
    assert resolve_platform(wrong_auth, binding) is None
    assert resolve_platform(job, ReviewedSourceBinding("acme", "R124", job, reviewed=True)) is None
