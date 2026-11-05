# SPDX-License-Identifier: AGPL-3.0-only
"""Offline browser proof for a native checkbox group with individual constraints."""
import pytest

from applypilot.answers import Answer, AnswerBank, AnswerSource, AnswerStatus
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot import FormAssistant, JobContext
from applypilot.copilot.service import answer_context
from applypilot.profile_v2 import ProfileV2
from test_audit_convergence_native import native_page  # noqa: F401 - shared Cloud-only page fixture


URL = "https://job-boards.greenhouse.io/fictional/jobs/123"
OPTIONS = ("English", "Spanish", "French", "German", "Italian")


@pytest.mark.parametrize(("required", "initial_checked"), [(True, False), (True, True), (False, True)])
def test_required_checkbox_conflict_is_held_without_reversing_confirmed_choices(
    native_page, required, initial_checked,
):
    controls = "".join(
        f'<label><input id="choice-{index}" type="checkbox" name="languages" value="{name}" '
        f'{"required" if required else ""} {"checked" if index == 4 and initial_checked else ""}>{name}</label>'
        for index, name in enumerate(OPTIONS)
    )
    page = native_page
    html = f"""<!doctype html><link rel="icon" href="data:,"><h1>Application</h1>
    <form data-application><label for="first">First name</label><input id="first" required>
    <fieldset aria-required="true"><legend>Language skills (check all that apply) *</legend>{controls}</fieldset>
    <button type="submit">Submit application</button></form><script>
    window.submits = 0; window.lastChanges = 0;
    document.querySelector('form').onsubmit = event => {{ event.preventDefault(); window.submits++; }};
    document.querySelector('#choice-4').onchange = () => window.lastChanges++;
    </script>"""
    requests = []

    def respond(route):
        request = route.request
        requests.append((request.method, request.url))
        if request.method == "GET" and request.url == URL:
            route.fulfill(status=200, content_type="text/html", body=html)
        else:
            route.abort()

    page.context.route("**/*", respond)
    fill_guard.install(page)
    page.goto(URL)
    job = JobContext(URL, "Fictional", "Engineer", location="US")
    fields = [item for item in AutofillEngine(page).discover() if item.control_type == "checkbox"]
    assert len(fields) == 5 and all(item.group_required and item.required == required for item in fields)
    bank = AnswerBank()
    first = fields[0]
    bank.approve(Answer(first.group_id, first.section_heading, OPTIONS[:4], AnswerSource.SAVED,
                        AnswerStatus.APPROVED, context_key=answer_context(URL, first), choices=first.options))
    profile = ProfileV2(contact={"first_name": "Ada"})
    assistant = FormAssistant(answer_bank=bank)
    output = assistant.run(page, profile, job, settings=AutofillSettings(dry_run=False))
    audits = {row["field"]["control_id"]: row for row in output["final_audits"]}
    assert all(page.locator(f"#choice-{index}").is_checked() and audits[f"choice-{index}"]["status"] == "filled"
               for index in range(4))
    last = page.locator("#choice-4")
    proposal = next(row for row in output["plan"]["fields"] if row["selector"] == "#choice-4")
    if required:
        assert last.is_checked() is initial_checked and page.evaluate("window.lastChanges") == 0
        assert proposal["state"] == "needs_review" and proposal["reason"] == "native_required_checkbox_needs_review"
        assert proposal["field_id"] in output["plan"]["required_unresolved"]
        assert "choice-4" not in audits and all(
            claim["field"]["control_id"] != "choice-4" for claim in output["filled_claims"]
        )
    else:
        assert not last.is_checked() and page.evaluate("window.lastChanges") == 1
        assert audits["choice-4"]["status"] == "filled" and not output["plan"]["required_unresolved"]
    assert requests == [("GET", URL)]
    assert page.evaluate("window.submits") == fill_guard.blocked_attempts(page) == 0
    assert output["submission_authorized"] is False
