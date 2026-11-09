# SPDX-License-Identifier: AGPL-3.0-only
from types import SimpleNamespace

import pytest

from applypilot.autofill import FieldState
from applypilot.autofill.navigation import ApplicationNavigation


def field(url, identifier="name", **extra):
    return FieldState(identifier, url, "#" + identifier, "input", "text", "First name", True, **extra)


@pytest.mark.parametrize("start,other", [
    ("https://job-boards.greenhouse.io/acme/jobs/123", "https://job-boards.greenhouse.io/acme/jobs/124"),
    ("https://jobs.lever.co/acme/123e4567-e89b-12d3-a456-426614174000", "https://jobs.lever.co/acme/123e4567-e89b-12d3-a456-426614174001"),
    ("https://acme.wd1.myworkdayjobs.com/en-US/Careers/job/Austin/Engineer_JR123", "https://acme.wd1.myworkdayjobs.com/en-US/Careers/job/Austin/Other_JR124"),
])
def test_another_requisition_blocks_before_next_write(start, other):
    page = SimpleNamespace(url=start)
    navigation = ApplicationNavigation(page, start)
    assert navigation.check([field(start)]) is None
    page.url = other
    assert navigation.check([field(other)]) == "application_scope_changed_requires_review"


def test_same_heading_same_url_repeated_controls_are_not_another_step():
    url = "https://jobs.example.test/apply/123"
    page = SimpleNamespace(url=url)
    navigation = ApplicationNavigation(page, url)
    assert navigation.enter_step([field(url)]) is None
    assert navigation.enter_step([field(url)]) == "repeated_page_requires_review"
    assert navigation.enter_step([field(url, "email")]) is None


def test_zero_controls_is_not_success():
    page = SimpleNamespace(url="https://jobs.example.test/apply/123")
    assert ApplicationNavigation(page, page.url).enter_step([]) == "no_application_fields_observed"


def test_embedded_posting_cannot_switch_to_another_job():
    page = SimpleNamespace(url="https://employer.example.test/careers/123")
    nav = ApplicationNavigation(page, page.url)
    first = "https://job-boards.greenhouse.io/acme/jobs/123"
    other = "https://job-boards.greenhouse.io/acme/jobs/124"
    assert nav.check([field(first, frame_index=1)]) is None
    assert nav.check([field(other, frame_index=1)]) == "application_frame_scope_changed_requires_review"


@pytest.mark.parametrize("url", ["https://www.linkedin.com/jobs/view/123", "https://www.indeed.com/viewjob?jk=123"])
def test_native_job_board_apply_is_out_of_scope(url):
    assert ApplicationNavigation(SimpleNamespace(url=url), url).check() == "job_board_native_application_excluded"


def test_invalid_explicit_binding_cannot_fall_back_to_unreviewed_url():
    url = "https://employer.example.test/careers/123"
    nav = ApplicationNavigation(SimpleNamespace(url=url), url, {"reviewed": False})
    assert nav.check() == "invalid_application_source_binding"


def test_external_frame_is_not_promoted_to_a_trusted_application():
    url = "https://employer.example.test/careers/123"
    nav = ApplicationNavigation(SimpleNamespace(url=url), url)
    assert nav.check([field("https://unrelated.example.test/contact", frame_index=1)]) == "unbound_application_frame_requires_review"


def test_fragment_router_cannot_hide_a_requisition_change():
    url = "https://job-boards.greenhouse.io/acme/jobs/123"
    page = SimpleNamespace(url=url)
    nav = ApplicationNavigation(page, url)
    page.url = url + "#jobId=124"
    assert nav.check() == "invalid_application_url_requires_review"


WORKDAY = "https://acme.wd1.myworkdayjobs.com/en-US/External/job/Austin/Intern_JR42/apply/applyManually"
HOME = "https://acme.wd1.myworkdayjobs.com/en-US/External/userHome"


class ResumePage:
    def __init__(self, url=HOME, *, redirect=None):
        self.url, self.redirect, self.visits = url, redirect, []

    def goto(self, url, **kwargs):
        self.visits.append(url)
        self.url = self.redirect or url


def test_successful_auth_returns_only_to_the_selected_application():
    page = ResumePage()
    navigation = ApplicationNavigation(page, WORKDAY)
    assert navigation.resume_after_auth(timeout_ms=500) is None
    assert page.visits == [WORKDAY]
    assert navigation.check() is None


@pytest.mark.parametrize("destination", [
    HOME.replace("acme.wd1", "other.wd1"),
    HOME.replace("External", "OtherBoard"),
    HOME + "?redirect=" + WORKDAY.replace("JR42", "JR43"),
    WORKDAY.replace("JR42", "JR43"),
])
def test_auth_result_cannot_restore_from_unrelated_account_or_job(destination):
    page = ResumePage(destination)
    navigation = ApplicationNavigation(page, WORKDAY)
    assert navigation.resume_after_auth(timeout_ms=500) == "application_scope_changed_requires_review"
    assert page.visits == []


def test_auth_return_checks_the_actual_redirect_and_preserves_existing_application():
    page = ResumePage(redirect=WORKDAY.replace("JR42", "JR43"))
    assert ApplicationNavigation(page, WORKDAY).resume_after_auth(timeout_ms=500) == "application_scope_changed_requires_review"
    assert page.visits == [WORKDAY]
    page = ResumePage(WORKDAY)
    assert ApplicationNavigation(page, WORKDAY).resume_after_auth(timeout_ms=500) is None
    assert page.visits == []


@pytest.mark.parametrize("flags,fields,expected", [
    ({"confirmation": True}, [], "confirmation"),
    ({"review": True, "submit": True}, [], "review"),
    ({"review": True}, [], "unknown"),
    ({"account_home": True}, [], "account_home"),
    ({"overview": True}, [], "overview"),
    ({"overview": True}, [field(WORKDAY)], "application"),
])
def test_application_state_is_observed_without_granting_submission(flags, fields, expected):
    page = SimpleNamespace(url=WORKDAY, evaluate=lambda _script: flags)
    navigation = ApplicationNavigation(page, WORKDAY)
    assert navigation.surface(fields) == expected
    assert navigation.surface(fields, account_gate={"gate": "sign_in"}) == "account"
