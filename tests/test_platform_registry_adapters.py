# SPDX-License-Identifier: AGPL-3.0-only
"""Offline adapter integration; native browser qualification stays in Cloud."""

from types import SimpleNamespace

import pytest
from test_platform_registry import JOBS, UUID

from applypilot.autofill.adapters import _GATE, AtsAdapter, NativeSemanticAdapter, adapter_for_url
from applypilot.autofill.models import FieldState, FieldStatus
from applypilot.platforms import ReviewedSourceBinding


class Surface:
    def __init__(self, url, *, account=False):
        self.url = url
        self.account = account
        self.evaluations = []

    def evaluate(self, script):
        self.evaluations.append(script)
        assert script == _GATE, "native-semantic adapters must preserve the engine parser"
        return {"account_required": self.account, "application_controls": 1}


@pytest.mark.parametrize("family,job,application,other", JOBS, ids=[row[0] for row in JOBS])
def test_registry_drives_adapter_binding_and_rejects_another_job(family, job, application, other):
    adapter = adapter_for_url(job)
    assert adapter is not None and adapter.name == family
    assert adapter.match.same_application(application)
    assert adapter_for_url(other, adapter.match) is None
    bad_frame = Surface(other)
    gate = adapter.plan_gate(bad_frame)
    assert gate is not None and gate.code == "application_scope_changed_requires_review"
    assert bad_frame.evaluations == []
    assert isinstance(adapter, NativeSemanticAdapter) is (family not in {"workday", "smartrecruiters"})


@pytest.mark.parametrize("family,url", [
    ("greenhouse", JOBS[0][1]), ("lever", JOBS[1][1]), ("ashby", JOBS[2][1]),
    ("workable", JOBS[5][1]), ("bamboohr", JOBS[6][1]), ("jobvite", JOBS[7][1]),
    ("icims", JOBS[8][1]), ("oracle", JOBS[9][1]), ("taleo", JOBS[10][1]), ("successfactors", JOBS[11][1]),
])
def test_native_families_preserve_core_parser_labels_options_and_history_metadata(family, url):
    adapter = adapter_for_url(url)
    fields = [{"selector": "#school", "label": "University / school", "control_type": "custom-dropdown",
               "options": ["University of Oxford"], "history_group": "education", "history_index": 1,
               "stable_key": "native-existing-key", "nearby_text": "Keep existing help"}]
    assert adapter.discover(Surface(url), fields) is fields
    assert fields[0]["label"] == "University / school"
    assert fields[0]["options"] == ["University of Oxford"]
    assert fields[0]["history_group"] == "education" and fields[0]["history_index"] == 1
    assert adapter.discover(Surface(url, account=True), fields) == []


def test_core_three_recipe_compatibility_is_unchanged_by_native_adapter():
    for url in (JOBS[0][1], JOBS[1][1], JOBS[2][1]):
        field = FieldState("fixture", url, "#email", "input", "email", "Existing provider label")
        assert adapter_for_url(url).compatible("email", field)
    assert adapter_for_url(JOBS[5][1]).compatible("email", field) is False


class MultipleControl:
    def __init__(self):
        self.selected = []
        self.writes = 0

    def select_option(self, *, label):
        self.writes += 1
        self.selected = list(label)

    def evaluate(self, script):
        assert "selectedOptions" in script
        return list(self.selected)


def test_common_native_multiple_selection_has_exact_options_and_current_readback():
    url = JOBS[5][1]
    field = FieldState("languages", url, "#languages", "select", "select-multiple", "Languages",
                       options=("English", "French"))
    control = MultipleControl()
    engine = SimpleNamespace(_frame=lambda field: Surface(url), _locator=lambda frame, selector: control,
                             _scroll_to_field=lambda frame, selector: None, _await_native_render=lambda frame: None)
    adapter = adapter_for_url(url)
    action = adapter.write(engine, field, ["English", "French"])
    assert action.status is FieldStatus.FILLED and action.observed == ["English", "French"]
    assert control.writes == 1
    control.selected = ["English"]
    assert adapter.verify(engine, field, ["English", "French"]).status is FieldStatus.FAILED
    assert adapter.write(engine, field, ["German"]).status is FieldStatus.NEEDS_REVIEW
    assert adapter.write(engine, field, ["English", "English"]).status is FieldStatus.NEEDS_REVIEW
    assert control.writes == 1


def test_native_scalar_write_stays_with_engine_and_unknown_widget_stays_unsupported():
    url = JOBS[7][1]
    adapter = adapter_for_url(url)
    field = FieldState("name", url, "#name", "input", "text", "First name")
    assert adapter.write(None, field, "Morgan") is None
    field = FieldState("custom", url, "#custom", "div", "custom-dropdown", "Location")
    assert adapter.write(None, field, "Boston") is None


def test_adapter_run_rejects_changed_job_before_any_field_write():
    job, other = JOBS[0][1], JOBS[0][3]
    adapter = adapter_for_url(job)
    page = SimpleNamespace(url=other, main_frame=Surface(other))
    engine = SimpleNamespace(page=page, settings=SimpleNamespace(max_pages=2), discovery_errors=[], actions=[])
    assert adapter.run(engine, {"email": "synthetic@example.test"}) == []
    assert engine.discovery_errors == ["application_scope_changed_requires_review"]


def test_account_adapter_requires_prior_job_binding_and_does_not_discover_credentials():
    job = JOBS[3][1]
    login = "https://acme.wd5.myworkdayjobs.com/en-US/External/login"
    original = adapter_for_url(job)
    assert adapter_for_url(login) is None
    adapter = adapter_for_url(login, original.match)
    assert adapter is not None and adapter.match is original.match
    assert adapter.discover(Surface(login, account=True), [{"selector": "#password"}]) == []
    assert adapter_for_url(login.replace("acme", "other"), original.match) is None


def test_custom_reviewed_adapter_inherits_native_safety_and_requires_review_binding():
    job = "https://employer.example/jobs/REQ123"
    binding = ReviewedSourceBinding("employer", "REQ123", job, reviewed=True)
    assert adapter_for_url(job) is None
    adapter = adapter_for_url(job, binding)
    assert isinstance(adapter, NativeSemanticAdapter) and adapter.match.posting_id == "REQ123"
    assert adapter.match.application_origins == ("https://employer.example",)
    assert adapter_for_url("https://employer.example/contact", binding) is None


@pytest.mark.parametrize("url", [
    "https://jobs.lever.co/acme/" + UUID + "/account",
    "https://jobs.smartrecruiters.com/oneclick-ui/company/Acme/login",
    "https://acme.wd5.myworkdayjobs.com/en-US/External/login",
    "https://careers-acme.icims.com/connect",
    "https://jobs.jobvite.com/acme/contact",
    "https://employer.example/signup", "https://www.linkedin.com/jobs/view/123",
    "https://www.indeed.com/viewjob?jk=123",
])
def test_unbound_account_nonjob_and_native_board_routes_never_get_an_adapter(url):
    assert adapter_for_url(url) is None


def test_legacy_constructor_remains_available_without_widening_url_recognition():
    assert AtsAdapter("workday").name == "workday"
    assert adapter_for_url("https://jobs.smartrecruiters.com/") is None
