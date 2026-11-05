# SPDX-License-Identifier: AGPL-3.0-only
"""Cloud-only, offline Terra composition for an authored conditional explanation."""
from dataclasses import replace
from html import escape

import pytest

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import ResponsePolicy, is_authorized_response
from applypilot.autofill import AutofillEngine, AutofillSettings
from applypilot.autopilot import fill_guard
from applypilot.copilot.service import JobContext
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.profile_v2 import ProfileV2
from applypilot.terra_policy import TerraPolicy


JOB = JobContext("https://jobs.example.test/fictional/apply", "Fictional Motors", "Intern")
PRIOR = "Have you ever been employed by Fictional Motors or its affiliates? *"
FAMILY = "Do you have any relatives working previously or presently at Fictional Motors or its affiliates? *"
EXPLAIN = 'If you answered “Yes” to either of the questions above, please explain. *'
DATE_EXPLAIN = "If yes, please explain when you are available to start. *"
QUOTED_EXPLAIN = "“If yes, please explain when you are available to start.” *"


def _parent(identifier, question, *, combo=False):
    if combo:
        return f"""<div><label for="{identifier}">{escape(question)}</label>
          <div class="fixture-select__control" data-combobox>
            <div id="react-select-{identifier}-placeholder" class="fixture-select__placeholder">Select…</div>
            <input id="{identifier}" name="{identifier}" role="combobox" aria-required="true"
                   aria-controls="react-select-{identifier}-listbox" aria-expanded="false"
                   aria-describedby="react-select-{identifier}-placeholder" autocomplete="off">
          </div></div>"""
    return f"""<div><label for="{identifier}">{escape(question)}</label>
      <select id="{identifier}" name="{identifier}" required>
        <option value="" selected disabled>Choose</option>
        <option value="yes">Yes</option><option value="no">No</option>
      </select></div>"""


COMBO_SCRIPT = """
window.fixturePortals = [];
for (const input of [prior, family]) {
  const owner = input.closest('[data-combobox]');
  const menuId = input.getAttribute('aria-controls');
  function close() {
    document.getElementById(menuId)?.remove();
    input.setAttribute('aria-expanded', 'false');
  }
  function open() {
    if (document.getElementById(menuId)) return;
    const menu = document.createElement('div');
    menu.id = menuId;
    menu.setAttribute('role', 'listbox');
    for (const label of ['Yes', 'No']) {
      const option = document.createElement('div');
      option.setAttribute('role', 'option');
      option.textContent = label;
      option.addEventListener('click', () => {
        window.fixturePortals.push([input.id, menu.parentElement === document.body,
          menu.id === input.getAttribute('aria-controls'), [...menu.children].map(el => el.textContent)]);
        owner.querySelector('[id$="-placeholder"]')?.remove();
        owner.querySelector('[data-single-value]')?.remove();
        const selected = document.createElement('div');
        selected.setAttribute('data-single-value', '');
        selected.textContent = label;
        input.before(selected);
        input.value = '';
        input.setAttribute('aria-describedby', '');
        close();
        window.fixtureEvents.push([input.id, label.toLowerCase()]);
      });
      menu.append(option);
    }
    document.body.append(menu);
    input.setAttribute('aria-expanded', 'true');
  }
  input.addEventListener('click', open);
  input.addEventListener('keydown', event => {
    if (event.key === 'ArrowDown') { event.preventDefault(); open(); }
    if (event.key === 'Escape') { event.preventDefault(); close(); }
  });
}
"""


def _page_body(behavior):
    combo = behavior == "owned-combobox"
    intervening = """<div><label for="supplement">Optional cover letter</label>
      <input id="supplement" name="cover_letter" type="file" accept="application/pdf"></div>""" if behavior == "intervening-file" else ""
    drift = "true" if behavior == "parent-drift" else "false"
    swap_values = "true" if behavior == "value-drift" else "false"
    swap_labels = "true" if behavior == "option-label-drift" else "false"
    parents = _parent("prior", PRIOR, combo=combo) + _parent("family", FAMILY, combo=combo)
    question = {"section-prefixed": DATE_EXPLAIN, "quoted-section": QUOTED_EXPLAIN,
                "quoted-late-ready": QUOTED_EXPLAIN}.get(behavior, EXPLAIN)
    child = f'<div><label for="explain">{escape(question)}</label><textarea id="explain" name="explain" required></textarea></div>'
    questions = parents + intervening + child
    if behavior == "cross-group":
        questions = f'<fieldset id="parents">{parents}</fieldset><fieldset id="child">{child}</fieldset>'
    elif behavior == "same-group":
        questions = f'<fieldset id="parents">{questions}</fieldset>'
    elif behavior == "section-prefixed":
        questions = f'<fieldset><legend>Availability</legend>{child}</fieldset>' + parents
    elif behavior in {"quoted-section", "quoted-late-ready"}:
        questions = parents + f'<fieldset><legend>Availability</legend>{child}</fieldset>'
    return f"""<!doctype html><meta charset="utf-8"><link rel="icon" href="data:,">
      <form>{questions}
      <button type="submit">Submit</button></form>
      <script>
        const prior = document.getElementById('prior');
        const family = document.getElementById('family');
        const explain = document.getElementById('explain');
        let keepPriorYes = false;
        window.fixtureEvents = [];
        window.submitCount = 0;
        window.fixtureForcePriorYes = () => {{
          keepPriorYes = true;
          prior.value = 'yes';
        }};
        const parentValue = input => input.tagName === 'SELECT' ? input.value :
          (input.closest('[data-combobox]').querySelector('[data-single-value]')?.textContent || '').toLowerCase();
        for (const event of ['input', 'change', 'blur']) {{
          prior.addEventListener(event, () => {{ if (keepPriorYes) prior.value = 'yes'; }});
        }}
        prior.addEventListener('change', () => window.fixtureEvents.push(['prior', prior.value]));
        family.addEventListener('change', () => {{
          window.fixtureEvents.push(['family', family.value]);
          if ({drift} && family.value === 'no') {{
            window.fixtureForcePriorYes();
            window.fixtureEvents.push(['drift', prior.value]);
          }}
          if ({swap_values} && family.value === 'no') {{
            const [yes, no] = [...prior.options].filter(option => !option.disabled);
            yes.value = 'no';
            no.value = 'yes';
            window.fixtureEvents.push(['value-drift', prior.selectedOptions[0].text, prior.value]);
          }}
          if ({swap_labels} && family.value === 'no') {{
            prior.selectedOptions[0].label = 'Yes';
            window.fixtureEvents.push(['label-drift', prior.selectedOptions[0].label, prior.selectedOptions[0].text]);
          }}
        }});
        explain.addEventListener('input', () => {{
          window.fixtureEvents.push(['explain', explain.value, parentValue(prior), parentValue(family)]);
        }});
        document.querySelector('form').addEventListener('submit', event => {{
          event.preventDefault(); window.submitCount++;
        }});
        {COMBO_SCRIPT if combo else ''}
      </script>"""


@pytest.fixture
def page(monkeypatch):
    from playwright.sync_api import sync_playwright

    monkeypatch.setenv("PYTHON_KEYRING_BACKEND", "keyring.backends.fail.Keyring")
    monkeypatch.delenv("APPLYPILOT_KEYCHAIN", raising=False)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
        context = browser.new_context(service_workers="block", ignore_https_errors=False)
        yield context.new_page()
        context.close()
        browser.close()


def _rows(output, bucket, identifier):
    return [row for row in output[bucket] if row["field"]["control_id"] == identifier]


@pytest.mark.parametrize("behavior", [
    "intact", "owned-combobox", "same-group", "parent-drift", "scroll-drift", "intervening-file", "cross-group",
    "section-prefixed", "value-drift", "quoted-section", "quoted-late-ready", "option-label-drift",
])
def test_conditionally_inapplicable_explanation_requires_both_current_native_no_parents(page, tmp_path, monkeypatch, behavior):
    requests = []

    def respond(route):
        request = route.request.method, route.request.url
        requests.append(request)
        if request == ("GET", JOB.url) and len(requests) == 1:
            route.fulfill(status=200, content_type="text/html; charset=utf-8", body=_page_body(behavior))
        else:
            route.abort()

    def provider(*_args, **_kwargs):
        pytest.fail("This authored conditional must never call a model provider")

    monkeypatch.setattr("applypilot.apply.field_resolver.subprocess.run", provider)
    page.context.route("**/*", respond)
    fill_guard.install(page)
    page.goto(JOB.url, wait_until="domcontentloaded")
    if behavior == "owned-combobox":
        for identifier in ("prior", "family"):
            assert page.locator(f"#{identifier}").get_attribute("aria-describedby") == f"react-select-{identifier}-placeholder"
            assert page.locator(f"[data-combobox] #react-select-{identifier}-placeholder").inner_text() == "Select…"
    if behavior == "intervening-file":
        assert page.locator("form :is(select,input,textarea)").evaluate_all("els => els.map(el => el.id)") == [
            "prior", "family", "supplement", "explain",
        ]
    if behavior in {"same-group", "cross-group"}:
        assert page.locator("form legend").count() == 0
        assert page.locator("#parents :is(select,textarea)").evaluate_all("els => els.map(el => el.id)") == (
            ["prior", "family", "explain"] if behavior == "same-group" else ["prior", "family"]
        )
        assert page.locator("#explain").evaluate("el => el.form === document.querySelector('form')")
    boundary = []
    if behavior == "scroll-drift":
        original_scroll = AutofillEngine._scroll_to_field

        def drift_after_child_scroll(engine, frame, selector):
            original_scroll(engine, frame, selector)
            if selector == "#explain" and not boundary:
                boundary.append(frame.evaluate("""() => {
                  const values = ['prior', 'family'].map(id => document.getElementById(id).value);
                  window.fixtureForcePriorYes();
                  window.fixtureEvents.push(['scroll-drift', document.getElementById('prior').value]);
                  return values;
                }"""))

        monkeypatch.setattr(AutofillEngine, "_scroll_to_field", drift_after_child_scroll)
    profile = ProfileV2.model_validate({"start_date": {"earliest": "2028-06-01"}, "standing": {
        "employer_prior_employment": "No", "employer_family_affiliation": "No",
    }})
    original = profile.model_dump(mode="json")
    bank = AnswerBank()
    response_policy = ResponsePolicy(
        enabled=True, fingerprint="a" * 64, instruction_sha256="b" * 64, answer_bank_sha256=bank.fingerprint(),
        _instructions={"authority": "Fictional confirmed autonomous mode", "autonomous_answering": {
            "enabled": True, "allow_reasonable_grounded_inference": True, "ask_application_questions": False,
            "some_answer_errors_acceptable": True, "uncertainty_action": "record_and_continue",
            "unknown_optional": "leave_blank_or_decline",
            "unanswerable_required": "valid_nonassertive_option_or_skip_application",
        }},
    )
    assistant = TerraFormAssistant(
        policy=TerraPolicy(enabled=True, max_calls_per_job=2), fact_profile=original,
        worker_root=tmp_path / "terra", policy_app_dir=tmp_path, app_dir=tmp_path,
        settings=CopilotSettings(automatic_application_answers=True, tailor_resume=False),
        answer_bank=bank, response_policy=response_policy,
    )
    if behavior == "quoted-section":
        preview = assistant.plan(AutofillEngine(page).discover(), profile, JOB, allow_model_call=False)
        child, = [field for field in preview.fields if field.selector == "#explain"]
        assert child.state == "needs_review" and child.value is None
    elif behavior == "quoted-late-ready":
        plan_native = assistant.plan

        def later_plan_override(*args, **kwargs):
            plan = plan_native(*args, **kwargs)
            return replace(plan, fields=tuple(
                replace(field, state="ready", value="2028-06-01", reason="fixture generic mapping")
                if field.selector == "#explain" else field for field in plan.fields
            ))

        monkeypatch.setattr(assistant, "plan", later_plan_override)
    output = assistant.run(page, profile, JOB, settings=AutofillSettings(dry_run=False, allow_file_uploads=False))

    events = page.evaluate("window.fixtureEvents")
    assert events.index(["prior", "no"]) < events.index(["family", "no"])
    drifted = behavior in {"parent-drift", "scroll-drift"}
    if behavior == "owned-combobox":
        portals = page.evaluate("window.fixturePortals")
        for identifier in ("prior", "family"):
            assert page.locator(f"[data-combobox]:has(#{identifier}) [data-single-value]").inner_text() == "No"
            assert page.locator(f"#{identifier}").input_value() == ""
            assert page.locator(f"#{identifier}").get_attribute("aria-describedby") == ""
            assert page.locator(f"#react-select-{identifier}-placeholder").count() == 0
            assert [identifier, True, True, ["Yes", "No"]] in portals
    else:
        assert page.locator("#family").input_value() == "no"
        assert page.locator("#prior").input_value() == ("yes" if drifted or behavior == "value-drift" else "no")
    if behavior == "value-drift":
        assert ["value-drift", "No", "yes"] in events
        assert page.locator("#prior option:checked").inner_text() == "No"
    if behavior == "option-label-drift":
        assert ["label-drift", "Yes", "No"] in events
        assert page.locator("#prior option:checked").evaluate("el => [el.label, el.text, el.value]") == ["Yes", "No", "no"]
    if behavior == "scroll-drift":
        assert boundary == [["no", "no"]]
        assert events.index(["family", "no"]) < events.index(["scroll-drift", "yes"])
    for identifier in ("prior", "family"):
        assert any(row["status"] == "filled" and row["expected"] == "No"
                   for row in _rows(output, "filled_claims", identifier))
    prior, = _rows(output, "final_audits", "prior")
    family, = _rows(output, "final_audits", "family")
    assert family["status"] == "filled" and family["expected"] == "No"
    assert prior["status"] == ("failed" if drifted else "filled")
    child = next(field for field in output["plan"]["fields"] if field["selector"] == "#explain")
    if behavior == "section-prefixed":
        assert child["label"] == "Availability: " + DATE_EXPLAIN
    if behavior in {"quoted-section", "quoted-late-ready"}:
        assert child["label"] == "Availability: " + QUOTED_EXPLAIN
    if behavior == "quoted-late-ready":
        attempt, = _rows(output, "actions", "explain")
        assert attempt["reason"] == "conditional_parent_proof_missing"
    child_events = [event for event in events if event[0] == "explain"]
    if behavior in {"intact", "owned-combobox", "same-group"}:
        assert page.locator("#explain").input_value() == "N/A"
        assert child_events == [["explain", "N/A", "no", "no"]]
        assert events.index(["family", "no"]) < events.index(child_events[0])
        claim, = _rows(output, "filled_claims", "explain")
        audit, = _rows(output, "final_audits", "explain")
        for row in (claim, audit):
            assert (row["status"], row["expected"], row["observed"]) == ("filled", "N/A", "N/A")
        verified = [row["field"]["control_id"] for row in output["audit_history"] if row["status"] == "filled"]
        assert verified.index("prior") < verified.index("explain")
        assert verified.index("family") < verified.index("explain")
        assert child["field_id"] not in output["plan"]["required_unresolved"]
        assert tuple(child["conditional_parent_ids"]) == (prior["field"]["field_id"], family["field"]["field_id"])
        assert is_authorized_response(child, policy=response_policy, profile=profile, job=JOB)
        assert not is_authorized_response({**child, "conditional_parent_ids": tuple(reversed(child["conditional_parent_ids"]))},
                                          policy=response_policy, profile=profile, job=JOB)
    else:
        assert page.locator("#explain").input_value() == "" and not child_events
        assert not _rows(output, "filled_claims", "explain")
        assert not any(row["status"] == "filled" for row in _rows(output, "final_audits", "explain"))
        assert child["field_id"] in output["plan"]["required_unresolved"]
    assert profile.model_dump(mode="json") == original
    assert output["terra"]["enabled"] is True
    assert output["terra"]["calls"] == output["terra"]["completed_calls"] == 0
    assert output["terra"]["max_calls_per_job"] == 2
    assert requests == [("GET", JOB.url)]
    assert page.evaluate("window.submitCount") == fill_guard.blocked_attempts(page) == 0
    assert output["submission_authorized"] is False
