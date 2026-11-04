"""A loaded career-search page stays held after actual native inspection."""

from test_terra_autopilot_native import page as page  # noqa: PLC0414 - re-export the pytest fixture

from applypilot.autofill import AutofillSettings
from applypilot.autopilot.submit import _plan_reason
from applypilot.copilot import CopilotSettings, FormAssistant, JobContext
from applypilot.copilot.service import load_profile


def test_native_search_page_cannot_be_a_ready_application(page):
    page.set_content('''<!doctype html><form>
      <label for="search">Search</label><input id="search" type="text">
      <button type="submit">Search</button>
    </form><script>
      window.submitCount = 0;
      document.querySelector('form').addEventListener('submit', event => {
        event.preventDefault(); window.submitCount++;
      });
    </script>''')
    output = FormAssistant(settings=CopilotSettings(tailor_resume=False)).run(
        page, load_profile({"personal": {"full_name": "Example Candidate"}}),
        JobContext("https://example.test/job", "Example", "Engineer"),
        settings=AutofillSettings(dry_run=False),
    )
    assert len(output["plan"]["fields"]) == 1
    assert not output["final_audits"]
    assert _plan_reason(output["plan"], output["final_audits"]) == "no_verified_application_fields"
    assert page.locator("#search").input_value() == ""
    assert page.evaluate("window.submitCount") == 0
