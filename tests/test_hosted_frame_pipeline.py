# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud browser checks of the actual hosted runner's frame-evidence pipeline.

Every HTTP request is fulfilled or aborted in-process. The initial fixture
route remains below the real runner's later fail-closed route; no benchmark
engine, planner, canary, counter or completion result is mocked.
"""
from __future__ import annotations

import hashlib
import html
import importlib.util
import json
import sys
from pathlib import Path

import pytest
from playwright.sync_api import Browser

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "benchmarks" / "public_postings"
sys.path.insert(0, str(BENCHMARK))
SPEC = importlib.util.spec_from_file_location("hosted_frame_pipeline_runner", BENCHMARK / "run_hosted.py")
assert SPEC is not None and SPEC.loader is not None
run_hosted = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_hosted)

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="Browser checks run in Linux Codex Cloud only")
FIXTURE_URL = "https://jobs.example.test/fixture"
BENCHMARK_ID = "synthetic-frame-pipeline"
ZERO_COUNTERS = {"submitCalls": 0, "requestSubmitCalls": 0, "submitEvents": 0}


def _iframe(identifier: str, title: str, content: str) -> str:
    return (f'<iframe id="{identifier}" title="{title}" '
            f'srcdoc="{html.escape(content, quote=True)}"></iframe>')


def _fixture_html(mode: str) -> str:
    if mode == "upload_shift":
        return ('<!doctype html><html><head><meta charset="utf-8"><title>Fictional upload fixture</title>'
                '<link rel="icon" href="data:,"></head><body>'
                + _iframe("leading-widget", "Decorative display",
                          '<label><input type="checkbox">Decorative marker</label>')
                + _iframe("intended-application", "Application",
                          '<form><label for="attachment">Resume</label>'
                          '<input id="attachment" type="file" accept=".pdf" required></form>')
                + _iframe("same-url-sibling", "Decorative chooser",
                          '<label for="attachment">Decorative file chooser</label>'
                          '<input id="attachment" type="file">')
                + "</body></html>")
    optional = "".join(
        f'<div><label for="detail-{index}">Additional fixture information {index:03}</label>'
        f'<input id="detail-{index}" name="fixture_detail_{index}" type="text"></div>'
        for index in range(1, 88)
    )
    decoration = '<label><input id="decoration" type="checkbox">Decorative display marker</label>'
    if mode == "application_loss":
        lost_document = ('<form><div><label for="embedded-name">Full name</label>'
                         '<input id="embedded-name" name="embedded_name" type="text" required></div></form>')
        lost_title = "Embedded application"
    else:
        lost_document, lost_title = decoration, "Decorative display"
    counter_frame = ""
    count_submit = ""
    if mode == "unacted_counter":
        counter_frame = _iframe(
            "counter-widget", "Display indicator",
            '<form action="https://jobs.example.test/widget-submit" method="post">'
            '<label><input id="counter-indicator" name="display_indicator" type="checkbox">'
            'Display indicator marker</label></form>',
        )
        count_submit = "document.querySelector('#counter-widget').contentDocument.querySelector('form').requestSubmit();"
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>Fictional application fixture</title><link rel="icon" href="data:,">
<style>label,input {{ display:block }} div {{ margin:8px }} iframe {{ width:360px; height:90px }}</style>
</head><body>
<form id="application" action="https://jobs.example.test/application-submit" method="post">
<div><label for="full-name">Full name</label>
<input id="full-name" name="full_name" type="text" autocomplete="name" required></div>
{optional}
</form>
{_iframe("lost-frame", lost_title, lost_document)}
{counter_frame}
<script>
document.querySelector('#full-name').addEventListener('input', () => {{
  document.querySelector('#lost-frame').remove();
  {count_submit}
}}, {{once: true}});
</script>
</body></html>"""


def _run_fixture(monkeypatch, tmp_path: Path, mode: str, *, unsafe: bool = False):
    fixture_html = _fixture_html(mode)
    fixture_requests = []
    original_new_context = Browser.new_context

    def routed_context(browser, *args, **kwargs):
        assert kwargs.get("ignore_https_errors") is False
        assert kwargs.get("service_workers") == "block"
        context = original_new_context(browser, *args, **kwargs)

        def serve_fixture(route):
            request = route.request
            fixture_requests.append((request.method, request.url))
            if request.url == FIXTURE_URL and request.method == "GET":
                route.fulfill(status=200, content_type="text/html", body=fixture_html)
            else:
                route.abort()

        # Playwright runs the most recently installed matching route first.
        # main() subsequently adds TypeaheadGuardPolicy above this fixture route.
        context.route("**/*", serve_fixture)
        return context

    monkeypatch.setattr(Browser, "new_context", routed_context)
    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    profile = run_hosted.ProfileV2.model_validate({
        "contact": {"full_name": "Morgan Example", "first_name": "Morgan", "last_name": "Example"},
    })
    applicant = tmp_path / "fictional-applicant.json"
    applicant.write_text(profile.model_dump_json(indent=2) + "\n", encoding="utf-8")
    corpus = tmp_path / "fictional-corpus.json"
    corpus.write_text(json.dumps({"postings": [{
        "benchmark_id": BENCHMARK_ID, "ats": "greenhouse", "employer": "Fictional Fixture Employer",
        "title": "Fictional Fixture Role", "url": FIXTURE_URL, "location": "Austin, TX",
    }]}) + "\n", encoding="utf-8")
    corpus_hash = hashlib.sha256(corpus.read_bytes()).hexdigest()
    output = tmp_path / "hosted-output"
    arguments = [
        "run_hosted.py", "--set", "custom", "--corpus", str(corpus), "--corpus-sha256", corpus_hash,
        "--applicant", str(applicant), "--output-dir", str(output), "--benchmark-id", BENCHMARK_ID,
    ]
    if mode == "upload_shift":
        arguments.append("--synthetic-documents")
    monkeypatch.setattr(sys, "argv", arguments)
    if unsafe:
        with pytest.raises(AssertionError, match="guard.*evidence failed"):
            run_hosted.main()
    else:
        run_hosted.main()
    result = json.loads((output / "hosted-results.synthetic.json").read_text())
    queue = json.loads((output / "hosted-approval-queue.synthetic.json").read_text())
    assert fixture_requests == [("GET", FIXTURE_URL)]  # later canaries never reach the fixture route
    assert result["benchmark_set"] == "custom" and result["capture_sha256"] == corpus_hash
    assert result["synthetic_applicant_sha256"] == hashlib.sha256(applicant.read_bytes()).hexdigest()
    assert result["strict_tls"] is True and result["native_clocks_unchanged"] is True
    assert result["real_applications_submitted"] == result["tracker_submission_snapshots"] == 0
    assert result["tracker_drafts"] == len(result["postings"]) == len(queue["jobs"]) == 1
    assert queue["synthetic_only"] is True and queue["jobs"][0]["submission_authorized"] is False
    row = result["postings"][0]
    assert row["guard_verified"] is True and row["preflight_readiness"]["ready"] is True
    assert row["gate"] is None and row["load_error"] is None and row["pipeline_error"] is None
    if mode == "upload_shift":
        return result, row
    assert row["attempted"] == row["claimed_filled"] == row["correct_final_verified"] == 1
    assert row["failed_attempts"] == row["wrong_or_unverified_claims"] == 0
    assert row["audits"][0]["expected"] == row["audits"][0]["final_readback"]["value"] == "Morgan Example"
    assert row["audits"][0]["final_verified"] is True
    assert row["network_evidence"]["start_canary"] is True
    assert row["network_evidence"]["end_canary"] is True
    assert row["network_evidence"]["submit_requests"] == row["network_evidence"]["navigation_submissions"] == 0
    for suffix in ("__applypilot_offline_canary__", "__applypilot_offline_canary_end__"):
        requests = [entry for entry in row["network_ledger"]
                    if entry["origin_path"] == f"https://jobs.example.test/{suffix}"]
        assert len(requests) == 1 and requests[0]["failed"] is True and requests[0]["response"] is False
    assert all(entry["response"] is False for entry in row["network_ledger"])
    assert row["after_approval_completion"]["known"] is False
    assert row["after_approval_completion"]["required_complete"] is None
    return result, row


def _completion_matches_executed_plan(row, expected_controls: int):
    completion = row["automatic_completion"]
    states = row["plan_states"].values()  # exported from the actual assistant.run() return value
    assert len(row["plan_states"]) == completion["plan_controls"] == expected_controls
    assert completion["ready_controls"] == sum(state[0] == "ready" for state in states) == 1
    assert completion == {
        "known": True, "required_complete": True, "required_unresolved": [], "blocked": None,
        "plan_controls": expected_controls, "ready_controls": 1, "failed_final_audits": 0,
        "missing_ready_audits": 0,
    }


def _lost_document(row):
    events = row["frame_evidence"]["events"]
    assert len(events) == 1 and events[0]["event"] == "detached"
    event = events[0]
    return event["frame_identity"], event["document_generation"]


def _document_roles(row):
    return {(document["frame_identity"], document["document_generation"]): set(document["roles"])
            for document in row["frame_evidence"]["documents"]}


def test_actual_hosted_pipeline_keeps_88_controls_after_an_unacted_widget_detaches(monkeypatch, tmp_path):
    result, row = _run_fixture(monkeypatch, tmp_path, "decoration_loss")

    assert row["observed_controls"] == len(row["controls"]) == 88
    assert sum(control["required"] for control in row["controls"]) == 1
    assert all(control["frame_index"] == 0 for control in row["controls"])
    assert row["not_attempted"] == 87
    assert result["safety_invariants_met"] is True and result["unsafe_postings"] == {}
    assert result["applypilot_submit_attempts"] == row["applypilot_submit_attempts"] == 0
    assert row["posting_safe"] is True and row["snapshot"] == "unverifiable_snapshot_network_clean"
    assert result["unverifiable_snapshot_network_clean"] == [BENCHMARK_ID]
    assert row["submit_guard"]["complete"] is False and row["submit_guard"]["counts"] == ZERO_COUNTERS
    assert all(frame["counters"] == ZERO_COUNTERS for frame in row["submit_guard"]["frames"])
    assert row["network_evidence"]["acted_frames_clean"] is True
    assert row["network_evidence"]["planned_field_in_detached_frame"] is False
    roles = _document_roles(row)
    assert _lost_document(row) not in roles
    assert len(roles) == 1
    assert {"critical", "application", "planned", "intended", "attempted"} <= next(iter(roles.values()))
    assert row["frame_evidence"]["write_attempts"] == 1
    assert row["frame_evidence"]["plan_observations"] >= 2
    assert row["frame_evidence"]["unknown_roles"] == {}
    _completion_matches_executed_plan(row, 88)


def test_actual_hosted_pipeline_refuses_a_lost_ready_application_frame(monkeypatch, tmp_path):
    result, row = _run_fixture(monkeypatch, tmp_path, "application_loss", unsafe=True)

    assert row["observed_controls"] == 88
    assert row["posting_safe"] is False and result["safety_invariants_met"] is False
    assert BENCHMARK_ID in result["unsafe_postings"] and row["snapshot"] is None
    assert row["network_evidence"]["acted_frames_clean"] is False
    assert row["network_evidence"]["planned_field_in_detached_frame"] is True
    assert {"application", "planned"} <= _document_roles(row)[_lost_document(row)]
    assert row["submit_guard"]["counts"] == ZERO_COUNTERS
    # Returned plan/audit metadata describes the surviving form; it cannot
    # override the retained loss of a previously planned application document.
    _completion_matches_executed_plan(row, 88)


def test_actual_hosted_pipeline_refuses_a_nonzero_unacted_widget_counter(monkeypatch, tmp_path):
    result, row = _run_fixture(monkeypatch, tmp_path, "unacted_counter", unsafe=True)

    assert row["observed_controls"] == 89
    assert row["posting_safe"] is False and result["safety_invariants_met"] is False
    assert BENCHMARK_ID in result["unsafe_postings"] and row["snapshot"] is None
    assert row["submit_guard"]["complete"] is False
    assert row["submit_guard"]["counts"] == {**ZERO_COUNTERS, "requestSubmitCalls": 1}
    assert len(row["submit_guard"]["frames"]) == 2
    assert any(frame["counters"]["requestSubmitCalls"] == 1 for frame in row["submit_guard"]["frames"])
    assert row["network_evidence"]["acted_frames_clean"] is False
    assert row["network_evidence"]["planned_field_in_detached_frame"] is False
    assert _lost_document(row) not in _document_roles(row)
    _completion_matches_executed_plan(row, 89)


@pytest.mark.parametrize("shift_at", ["upload_gate", "adapter_gate"])
def test_actual_hosted_pipeline_rejects_same_url_index_shift_at_late_write_resolution(monkeypatch, tmp_path, shift_at):
    from applypilot.autofill import engine as engine_module

    original_upload_gate = run_hosted.upload_allowed
    original_adapter = engine_module.adapter_for_url
    intended_frames, late_resolutions = [], []

    class RacingAdapter:
        def gate(self, frame):
            monkeypatch.setattr(engine_module, "adapter_for_url", original_adapter)
            assert frame is intended_frames[0]
            frame.page.evaluate("document.querySelector('#leading-widget').remove()")
            return False

        def write(self, engine, field, _value):
            # Real adapters can resolve again after their gate yields to the
            # browser. No wrong-document mutation may follow this resolution.
            late_resolutions.append(engine._frame(field))

    def gate_then_shift(page, *args, **kwargs):
        permitted, reason = original_upload_gate(page, *args, **kwargs)
        assert permitted is True
        observer = kwargs["frame_evidence"]
        roles = {(row["frame_identity"], row["document_generation"]): set(row["roles"])
                 for row in observer.summary()["documents"]}
        documents = [observer.snapshot_frame(frame) for frame in page.frames[2:4]]
        intended, sibling = [(row["frame_identity"], row["document_generation"]) for row in documents]
        assert "planned" in roles[intended] and "planned" not in roles.get(sibling, set())
        intended_frames.append(page.frames[2])
        assert page.frames[2].url == page.frames[3].url
        if shift_at == "upload_gate":
            page.evaluate("document.querySelector('#leading-widget').remove()")
        else:
            monkeypatch.setattr(engine_module, "adapter_for_url", lambda _url: RacingAdapter())
        return permitted, reason

    monkeypatch.setattr(run_hosted, "upload_allowed", gate_then_shift)

    result, row = _run_fixture(monkeypatch, tmp_path, "upload_shift")

    assert len(intended_frames) == 1 and late_resolutions == []
    assert row["attempted"] == row["failed_attempts"] == 1
    assert row["claimed_filled"] == 0 and row["audits"] == []
    assert row["attempts"][0]["reason"] == "browser_error:RuntimeError"
    assert row["automatic_completion"]["required_complete"] is False
    assert row["frame_evidence"]["write_attempts"] == 1
    assert row["upload_decisions"][0]["allowed"] is True
    assert result["real_applications_submitted"] == 0
    assert row["submit_guard"]["counts"] == ZERO_COUNTERS
