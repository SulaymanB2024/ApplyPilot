# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from types import SimpleNamespace

from applypilot.autofill import AutofillSettings, FieldState
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot import service
from applypilot.profile_v2 import ProfileV2


def test_search_only_retains_observations_without_planning_or_native_mutation(monkeypatch):
    job = service.JobContext("https://employer.example/jobs/42", "Example", "Engineer")
    fields = [FieldState("search", job.url, "#search", "input", "text", "Search")]

    class Engine:
        def __init__(self, *_):
            self.discovery_errors = []

        def discover(self):
            return fields

        def enumerate_options(self, *_):
            raise AssertionError("a blocked page cannot open menus")

        def _write(self, *_):
            raise AssertionError("a blocked page cannot write")

    assistant = service.FormAssistant()

    def no_plan(*_, **__):
        raise AssertionError("a blocked page cannot invoke a planner or Terra")

    monkeypatch.setattr(service, "AutofillEngine", Engine)
    monkeypatch.setattr(service, "page_job_location", lambda _: None)
    monkeypatch.setattr(service, "detect_account_gate", lambda *_: None)
    monkeypatch.setattr(assistant, "plan", no_plan)
    output = assistant.run(SimpleNamespace(url=job.url), ProfileV2(), job, settings=AutofillSettings(dry_run=False))
    assert output["blocked"] == "no_application_fields_observed"
    assert [(field["field_id"], field["state"], field["value"]) for field in output["plan"]["fields"]] == [
        ("search", "needs_review", None),
    ]
    assert output["actions"] == output["filled_claims"] == output["final_audits"] == []
    assert _plan_reason(output["plan"], output["final_audits"]) == "no_verified_application_fields"
