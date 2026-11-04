# SPDX-License-Identifier: AGPL-3.0-only
"""Focused ATS coverage, real offline readbacks, and non-submission negatives."""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path

import pytest

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldStatus
from applypilot.autofill.adapters import adapter_for_url
from applypilot.recipes import RecipeExecutor, load_recipe, match_recipe
from applypilot.recipes.executor import _get
from ats2_support import FIXTURES, PROFILE, public_fixtures, public_replay


@pytest.fixture(scope="module")
def browser():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        options = (
            {"executable_path": os.environ["APPLYPILOT_TEST_CHROMIUM"]}
            if os.environ.get("APPLYPILOT_TEST_CHROMIUM")
            else {}
        )
        instance = p.chromium.launch(headless=True, **options)
        yield instance
        instance.close()


@pytest.fixture
def page(browser):
    context = browser.new_context(service_workers="block")
    context.set_offline(True)
    context.route("**/*", lambda route: route.abort())
    result = context.new_page()
    yield result
    context.close()


def mount(page, ats, html):
    url = (
        "https://example.wd5.myworkdayjobs.com/en-US/jobs/job/Example_R1/apply"
        if ats == "workday"
        else "https://jobs.smartrecruiters.com/oneclick-ui/company/Example/publication/fixture"
    )
    page.route(url, lambda route: route.fulfill(body=html, content_type="text/html"))
    page.goto(url)


@pytest.mark.parametrize("ats", ["workday", "smartrecruiters"])
def test_public_inventory_has_six_source_bound_records_and_every_control_classified(ats):
    records = public_fixtures(ats)
    assert len(records) == 6
    assert len({r["url"] for r in records}) == 6
    source = Path(__file__).parents[1] / "benchmarks/public_postings/captures.json"
    data = json.loads(source.read_text())
    for record in records:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == record["source"]["sha256"]
        original = next(r for r in data["postings"] if r["benchmark_id"] == record["benchmark_id"])
        digest = hashlib.sha256(json.dumps(original, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        assert digest == record["source"]["record_sha256"]
        assert record["source"]["method"] == "hosted DOM read only; no values entered"
        assert not record["later_pages"]["observed"]
        assert len(record["fields"]) == len(original["fields"])
        assert all(f["inventory"]["policy"] for f in record["fields"])
    if ats == "workday":
        assert all(r["gate"] == "account_required" and not r["fields"] for r in records)
    else:
        assert sum(len(r["fields"]) for r in records) == 85
        assert {f["control_type"] for r in records for f in r["fields"]} == {
            "text",
            "email",
            "tel",
            "textarea",
            "file",
            "custom-dropdown",
        }


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://nvidia.wd5.myworkdayjobs.com/en-US/jobs/job/Test_R1/apply/applyManually", "workday"),
        ("https://tenant.wd1.myworkdaysite.com/recruiting/tenant/External/job/Test/R1", "workday"),
        ("https://jobs.smartrecruiters.com/Example/744000123-test", "smartrecruiters"),
        (
            "https://jobs.smartrecruiters.com/oneclick-ui/company/Example/publication/fixture?dcr_ci=Example",
            "smartrecruiters",
        ),
        ("http://jobs.smartrecruiters.com/Example/744000123-test", None),
        ("https://jobs.smartrecruiters.com.evil.test/Example/744000123-test", None),
        ("https://nvidia.wd5.myworkdayjobs.com.evil.test/job/a", None),
        ("https://user:password@jobs.smartrecruiters.com/Example/744000123-test", None),
        ("https://jobs.smartrecruiters.com:444/Example/744000123-test", None),
        ("https://jobs.smartrecruiters.com/", None),
        ("https://example.wd5.myworkdayjobs.com/en-US/search", None),
        ("https://job-boards.greenhouse.io/Example/jobs/123", "greenhouse"),
    ],
)
def test_detect_trusted_application_origins(url, expected):
    adapter = adapter_for_url(url)
    assert (adapter.name if adapter else None) == expected
    if expected:
        assert match_recipe(url).name == expected


def test_profile_link_resolution_does_not_choose_ambiguous_records():
    assert _get(PROFILE, "links.linkedin") == "https://www.linkedin.com/in/example-fixture"
    ambiguous = copy.deepcopy(PROFILE)
    ambiguous["links"].append(ambiguous["links"][0])
    assert _get(ambiguous, "links.linkedin") is None


@pytest.mark.parametrize("record", public_fixtures("smartrecruiters"), ids=lambda r: r["benchmark_id"])
def test_browser_public_smartrecruiters_correct_control_share(page, record):
    mount(page, "smartrecruiters", public_replay(record))
    executor = RecipeExecutor(page, load_recipe("smartrecruiters"), settings=AutofillSettings(dry_run=False))
    fields = executor.engine.discover()
    assert len(fields) == len(record["fields"])
    outcomes = executor.execute(PROFILE)
    claimed = [a for a in executor.engine.actions if a.status == FieldStatus.FILLED]
    gold = {
        f["control_id"]: _get(PROFILE, f["inventory"]["profile_path"])
        for f in record["fields"]
        if _get(PROFILE, f["inventory"]["profile_path"]) is not None
    }
    assert len(claimed) == len(gold) == 7
    assert {a.field.control_id for a in claimed} == set(gold)
    for action in claimed:
        # Independent direct DOM read, not the engine's claimed observed value.
        assert page.locator(f'input[id="{action.field.control_id}"]').input_value() == gold[action.field.control_id]
        assert executor.engine.verify(action.field, gold[action.field.control_id]).status == FieldStatus.FILLED
    assert sum(o.state == "filled" for o in outcomes) == 7
    assert not executor.engine.discovery_errors
    assert page.evaluate("window.submissions") == 0


@pytest.mark.parametrize("record", public_fixtures("workday"), ids=lambda r: r["benchmark_id"])
def test_browser_workday_gates_have_no_fabricated_fill_denominator(page, record):
    mount(page, "workday", public_replay(record))
    executor = RecipeExecutor(
        page, load_recipe("workday"), settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True)
    )
    assert executor.engine.discover() == []
    assert executor.engine.discovery_errors == ["account required at example"]
    result = executor.execute(PROFILE)
    assert len(result) == 1 and result[0].reason == "account required at example"
    assert not executor.engine.actions


def test_browser_workday_multipage_repeated_histories_and_review_boundary(page):
    mount(page, "workday", (FIXTURES / "workday/multipage.synthetic.html").read_text())
    executor = RecipeExecutor(
        page, load_recipe("workday"), settings=AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True)
    )
    result = executor.execute(PROFILE)
    assert page.evaluate("window.step") == 2  # stops at required unknown authorization
    assert any(o.reason == "required_or_unverified_fields_need_review" for o in result)
    writes = [a for a in executor.engine.actions if a.status == FieldStatus.FILLED]
    assert len(writes) == 36, [(o.target, o.state, o.reason) for o in result if o.state in {"needs_review", "failed"}]
    assert all(a.status == FieldStatus.FILLED for a in executor.engine.actions)
    snapshots = page.evaluate("window.snapshots")
    assert snapshots[0] == [
        "Morgan",
        "Example",
        "Morgan",
        "morgan@example.test",
        "+15125550123",
        "100 Example Street",
        "Austin",
        "78701",
        "United States",
        "Texas",
    ]
    assert snapshots[1] == [
        "Example University",
        "BS",
        "Computer Science",
        "2024-05-01",
        False,
        "Second University",
        "MS",
        "Data Science",
        "2026-05-01",
        False,
        "Example Labs",
        "Engineer",
        "Austin",
        "1",
        "2020",
        "12",
        "2022",
        False,
        "Example Studio",
        "Developer",
        "Remote",
        "2",
        "2023",
        "8",
        "2025",
        False,
        [],
    ]
    assert page.evaluate("window.submissions") == 0


def test_browser_smartrecruiters_same_heading_shadow_page_changes_and_no_submit(page):
    mount(page, "smartrecruiters", (FIXTURES / "smartrecruiters/multipage.synthetic.html").read_text())
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    values = {
        "first name": "Morgan",
        "last name": "Example",
        "email": "morgan@example.test",
        "confirm your email": "morgan@example.test",
        "website": "https://example.test",
        "linkedin": "https://www.linkedin.com/in/example-fixture",
        "i agree to the privacy terms": True,
        "why this company?": "Explicit synthetic test answer",
    }
    actions = engine.run(values)
    assert page.evaluate("window.step") == 3
    assert len([a for a in actions if a.status == FieldStatus.FILLED]) == 8
    assert page.evaluate("window.submissions") == 0
    assert not engine.discovery_errors


@pytest.mark.parametrize("settings", [{}, {"dry_run": False}, {"fill_all_pages": True, "auto_continue": True}])
def test_browser_navigation_requires_both_permissions_and_a_real_write(page, settings):
    mount(page, "smartrecruiters", (FIXTURES / "smartrecruiters/multipage.synthetic.html").read_text())
    engine = AutofillEngine(page, AutofillSettings(**settings))
    engine.run(
        {
            "first name": "Morgan",
            "last name": "Example",
            "email": "morgan@example.test",
            "confirm your email": "morgan@example.test",
        }
    )
    assert page.evaluate("window.step") == 0


@pytest.mark.parametrize("kind", ["submit", "default", "final-label", "loop", "no-change"])
def test_browser_navigation_refuses_submit_loops_and_no_change(page, kind):
    attrs = (
        'type="button"' if kind in {"loop", "no-change", "final-label"} else 'type="submit"' if kind == "submit" else ""
    )
    label = "Submit application" if kind == "final-label" else "Save and Continue"
    handler = "window.clicks++" if kind == "loop" else ""
    html = f'<form onsubmit="window.submissions++;event.preventDefault()"><label>Email<input data-automation-id="email"></label><button {attrs} onclick="{handler}">{label}</button></form><script>window.submissions=0;window.clicks=0</script>'
    mount(page, "workday", html)
    engine = AutofillEngine(
        page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True, page_change_timeout_ms=50)
    )
    engine.run({"email": "morgan@example.test"})
    assert page.evaluate("window.submissions") == 0
    assert page.evaluate("window.clicks") <= 1
    if kind in {"loop", "no-change"}:
        assert engine.discovery_errors == ["navigation_did_not_change_the_observed_page"]


def test_browser_dropdown_exact_owned_choice_and_stale_readback(page):
    mount(
        page,
        "workday",
        """<form><label id="label">Country</label><button id="country" type="button" aria-labelledby="label" aria-haspopup="listbox" aria-controls="countries">Select</button>
    <div id="countries" role="listbox"><div role="option" onclick="document.querySelector('#country').textContent=this.textContent">United States</div></div>
    <div id="other" role="listbox"><div role="option">United States</div></div></form>""",
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    assert field.control_type == "ats-dropdown"
    assert engine._write(field, "United").status != FieldStatus.FILLED
    assert engine._write(field, "United States").status == FieldStatus.FILLED
    page.locator("#country").evaluate("el => el.textContent='United States Minor Outlying Islands'")
    assert engine.verify(field, "United States").status == FieldStatus.FAILED


def test_browser_duplicate_options_and_uncommitted_city_require_review(page):
    mount(
        page,
        "smartrecruiters",
        """<input id="city" aria-label="City" role="combobox" aria-controls="cities" value="Austin" data-selected-id="stale">
    <div role="listbox" id="cities"><div role="option" data-id="new">Austin</div><div role="option" data-id="other">Austin</div></div>""",
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    assert field.control_type == "ats-autocomplete"
    assert engine._write(field, "Austin").status == FieldStatus.NEEDS_REVIEW
    page.locator('[data-id="other"]').evaluate("el => el.remove()")
    assert engine._write(field, "Austin").reason == "location_selection_not_committed"
    assert engine.verify(field, "Austin").status == FieldStatus.FAILED
    page.locator("#city").evaluate("el => el.setAttribute('data-selected-id','new')")
    assert engine._write(field, "Austin").reason == "location_selection_not_committed"
    page.locator('[data-id="new"]').evaluate(
        "el => el.onclick=() => { document.querySelector('#city').setAttribute('data-selected-id','new'); }"
    )
    page.locator("#city").evaluate("el => el.setAttribute('data-selected-id','stale')")
    assert engine._write(field, "Austin").status == FieldStatus.FILLED
    page.locator("#city").evaluate("el => el.setAttribute('data-selected-id','other')")
    assert engine.verify(field, "Austin").status == FieldStatus.FAILED


def test_browser_required_checkbox_false_blocks_navigation_and_page_limit_is_bounded(page):
    mount(
        page,
        "smartrecruiters",
        '<form><label>Consent<input type="checkbox" required></label><button type="button" onclick="window.clicks++">Next</button></form><script>window.clicks=0</script>',
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    engine.run({"consent": False})
    assert page.evaluate("window.clicks") == 0
    assert engine.discovery_errors == ["required_or_unverified_fields_need_review"]
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True, max_pages=1))
    engine.run({"consent": True})
    assert engine.discovery_errors == ["page_limit_requires_review"]


def test_browser_upload_permission_native_and_aria_controls_and_ambiguous_recipe(page, tmp_path):
    mount(
        page,
        "workday",
        """<form><label>Resume<input data-automation-id="file-upload-input-ref" type="file"></label>
    <label>Available date<input type="date"></label><label>Notes<textarea></textarea></label><label>Authorized?<input type="radio" name="auth" value="yes"></label>
    <button type="button" role="checkbox" aria-label="Explicit checkbox" aria-checked="false" onclick="this.setAttribute('aria-checked',this.getAttribute('aria-checked')==='true'?'false':'true')"></button>
    <button type="button" role="radio" aria-label="Explicit radio" aria-checked="false" onclick="this.setAttribute('aria-checked','true')"></button></form>""",
    )
    resume = tmp_path / "synthetic.txt"
    resume.write_text("Synthetic applicant fixture")
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    fields = {f.label: f for f in engine.discover()}
    assert engine._write(fields["Resume"], str(resume)).status == FieldStatus.NEEDS_REVIEW
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, allow_file_uploads=True))
    assert engine._write(fields["Resume"], str(resume)).status == FieldStatus.FAILED
    assert page.locator(fields["Resume"].selector).evaluate("element => element.files.length") == 0
    fields = {field.label: field for field in engine.discover()}
    for label, value in {
        "Resume": str(resume),
        "Available date": "2026-11-01",
        "Notes": "Explicit synthetic answer",
        "Authorized?": True,
        "Explicit checkbox": True,
        "Explicit radio": True,
    }.items():
        assert engine._write(fields[label], value).status == FieldStatus.FILLED
    assert engine._write(fields["Explicit checkbox"], "false").status == FieldStatus.NEEDS_REVIEW
    page.evaluate(
        "() => document.body.insertAdjacentHTML('beforeend', '<input data-automation-id=legalNameSection_firstName><input data-automation-id=legalNameSection_firstName>')"
    )
    result = RecipeExecutor(page, load_recipe("workday"), settings=AutofillSettings(dry_run=False)).execute(PROFILE)
    assert any(o.target == "first_name" and o.state == "needs_review" for o in result)


def test_browser_multiple_choice_requires_exact_offered_set_and_verifies_later_changes(page):
    mount(
        page,
        "workday",
        "<label>Skills<select multiple><option>Python</option><option>SQL</option><option>Rust</option></select></label>",
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    field = engine.discover()[0]
    assert field.control_type == "select-multiple"
    assert engine._write(field, ["Python", "Invented"]).status == FieldStatus.NEEDS_REVIEW
    assert engine._write(field, ["Python", "SQL"]).status == FieldStatus.FILLED
    assert engine.verify(field, ["SQL", "Python"]).status == FieldStatus.FILLED
    page.locator("select").select_option(label="Rust")
    assert engine.verify(field, ["Python", "SQL"]).status == FieldStatus.FAILED


def test_browser_gate_in_shadow_and_late_semantics_change_block_writes_or_navigation(page):
    mount(
        page,
        "smartrecruiters",
        '<div id="host"></div><script>document.querySelector("#host").attachShadow({mode:"open"}).innerHTML="<h2>Sign In</h2><label>Email<input type=email></label>"</script>',
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False))
    assert engine.discover() == [] and engine.discovery_errors == ["account required at jobs.smartrecruiters.com"]
    page.locator("#host").evaluate(
        'el => el.shadowRoot.innerHTML="<div data-automation-id=captcha style=width:300px;height:200px>Applicant challenge</div>"'
    )
    assert engine.discover() == [] and engine.discovery_errors == [
        "challenge requires user action at jobs.smartrecruiters.com"
    ]
    mount(
        page,
        "smartrecruiters",
        """<form><label for="name" id="label">Full name</label><input id="name"><label>Email<input type="email" oninput="document.querySelector('#label').textContent='Emergency contact name'"></label><button type="button" onclick="window.clicks++">Next</button></form><script>window.clicks=0</script>""",
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    actions = engine.run({"full name": "Morgan Example", "email": "morgan@example.test"})
    assert any(a.reason == "control_semantics_changed_after_other_writes" for a in actions)
    assert page.evaluate("window.clicks") == 0


def test_browser_recipe_restart_reuses_existing_history_and_dry_run_adds_nothing(page):
    mount(page, "workday", (FIXTURES / "workday/multipage.synthetic.html").read_text())
    page.evaluate("next()")
    dry = RecipeExecutor(page, load_recipe("workday"))
    dry.execute(PROFILE)
    assert page.locator("fieldset").count() == 2
    live = RecipeExecutor(page, load_recipe("workday"), settings=AutofillSettings(dry_run=False))
    live.execute(PROFILE)
    assert page.locator("fieldset").count() == 4
    # A fresh adapter/engine after a user revisits the page must not duplicate rows.
    restarted = RecipeExecutor(page, load_recipe("workday"), settings=AutofillSettings(dry_run=False))
    restarted.execute(PROFILE)
    assert page.locator("fieldset").count() == 4
    assert page.evaluate("window.submissions") == 0


def test_browser_navigation_rejects_a_different_requisition(page):
    mount(
        page,
        "workday",
        "<label>Email<input></label><button type=\"button\" onclick=\"history.pushState({},'','/en-US/jobs/job/Other_R2/apply');document.querySelector('input').value=''\">Save and Continue</button>",
    )
    engine = AutofillEngine(page, AutofillSettings(dry_run=False, fill_all_pages=True, auto_continue=True))
    engine.run({"email": "morgan@example.test"})
    assert engine.discovery_errors == ["application_scope_changed_requires_review"]
    assert page.locator("input").input_value() == ""


def test_browser_nested_captured_shadow_boundaries_are_discovered(page):
    mount(page, "smartrecruiters", (FIXTURES / "smartrecruiters/nested-shadow.synthetic.html").read_text())
    engine = AutofillEngine(page)
    fields = engine.discover()
    assert len(fields) == 4
    assert {f.control_id for f in fields} == {
        "first-name-input",
        "email-input",
        "spl-form-element_5",
        "spl-form-element_12",
    }
    assert next(f for f in fields if f.label == "Phone number").selector.count(">>>") == 2
    assert next(f for f in fields if f.label == "Country code").selector.count(">>>") == 2


_WIDGETS = (
    '<form><label>Email<input type="email"></label></form>'
    '<div class="h-captcha" data-sitekey="example" style="width:300px;height:80px"></div>'
    # The captured Lever and Ashby widgets: an hCaptcha checkbox frame and a reCAPTCHA Enterprise badge.
    '<iframe srcdoc="widget" title="Widget containing checkbox for hCaptcha security challenge"'
    ' src="https://newassets.hcaptcha.com/captcha/v1/x/static/hcaptcha-enclave.html" style="width:300px;height:80px"></iframe>'
    '<iframe srcdoc="badge" title="reCAPTCHA" src="https://www.recaptcha.net/recaptcha/enterprise/anchor?size=invisible"'
    ' style="width:256px;height:60px"></iframe>'
    '<div id="challenge" style="visibility:hidden"><iframe srcdoc="puzzle" title="Main content of the hCaptcha challenge"'
    ' src="https://newassets.hcaptcha.com/captcha/v1/x/static/hcaptcha-enclave.html"'
    ' style="width:400px;height:600px"></iframe></div>'
)


def test_browser_a_passive_captcha_widget_is_not_a_challenge_until_one_is_shown(page):
    mount(page, "smartrecruiters", _WIDGETS)
    engine = AutofillEngine(page)
    assert [field.label for field in engine.discover()] == ["Email"]  # sitekey, checkbox and badge: not a challenge
    assert not any("challenge" in error for error in engine.discovery_errors)
    page.locator("#challenge").evaluate("el => { el.style.visibility = 'visible'; }")  # the puzzle opens
    assert engine.discover() == []
    assert "challenge requires user action at jobs.smartrecruiters.com" in engine.discovery_errors


def test_browser_a_shown_recaptcha_image_challenge_is_a_challenge(page):
    mount(page, "smartrecruiters", '<form><label>Email<input type="email"></label></form>'
          '<iframe srcdoc="puzzle" src="https://www.google.com/recaptcha/api2/bframe?k=example"'
          ' style="width:400px;height:580px"></iframe>')
    engine = AutofillEngine(page)
    assert engine.discover() == []
    assert "challenge requires user action at jobs.smartrecruiters.com" in engine.discovery_errors


def test_browser_provider_challenge_is_a_gate_instead_of_an_empty_form(page):
    mount(page, "smartrecruiters", (FIXTURES / "smartrecruiters/provider-challenge.synthetic.html").read_text())
    engine = AutofillEngine(page)
    assert engine.discover() == []
    assert engine.discovery_errors == ["challenge requires user action at jobs.smartrecruiters.com"]
