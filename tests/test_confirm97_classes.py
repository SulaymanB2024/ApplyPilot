# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The CONFIRM-97 failure classes G2–G7 (keyer, 11-01), each as a general rule on made-up fields.

The keyer gave classes only, no postings or labels; these wordings are invented to match each class.
"""
from __future__ import annotations

from applypilot.autofill import AutofillEngine, AutofillSettings, FieldState
from applypilot.copilot import FormAssistant, JobContext
from applypilot.profile_v2.migration import migrate_legacy_profile

JOB = JobContext("https://job-boards.greenhouse.io/example/jobs/1", "Example Co", "Analyst Intern",
                 location="San Francisco, CA")
PROFILE = migrate_legacy_profile({
    "personal": {"full_name": "Morgan Example", "email": "morgan@example.test", "phone": "415-555-0139",
                 "address": "1 Example Street", "city": "San Francisco", "province_state": "California",
                 "postal_code": "94107", "country": "United States",
                 "github_url": "https://github.com/morgan-example", "portfolio_url": "https://morgan.example.test"},
    "work_authorization": {"legally_authorized_to_work": True, "require_sponsorship": False},
    "education": {"school": "Example University", "primary_degree": "Bachelor of Science"},
})


def _plan(*fields: FieldState) -> dict:
    return {item.label: item for item in FormAssistant().plan(list(fields), PROFILE, JOB).fields}


def _field(name, control, label, required=True, options=()):
    return FieldState(name, JOB.url, "#" + name, "input", control, label, required, options=options)


def test_g2_a_component_of_the_home_address_takes_only_its_part() -> None:
    plan = _plan(_field("city", "text", "Home address: City"), _field("zip", "text", "Mailing address - Zip code"),
                 _field("whole", "text", "Current home address"))
    assert (plan["Home address: City"].state, plan["Home address: City"].value) == ("ready", "San Francisco")
    assert plan["Mailing address - Zip code"].value == "94107"
    assert "1 Example Street" in str(plan["Current home address"].value)  # the whole address still takes it all


def test_g3_a_free_text_where_are_you_located_takes_the_city_alone() -> None:
    plan = _plan(_field("where", "text", "Where are you currently located? (City, State)"),
                 _field("based", "text", "Where are you based?"))
    assert plan["Where are you currently located? (City, State)"].value == "San Francisco"
    assert plan["Where are you based?"].value == "San Francisco"


def test_g4_link_fields_follow_the_first_named_site_and_optional_showcases_stay_blank() -> None:
    plan = _plan(_field("profiles", "text", "Additional profiles", required=False),
                 _field("proud", "textarea", "Share a project you're proud of (links welcome)", required=False),
                 _field("sites", "text", "GitHub / Portfolio / Twitter", required=False))
    assert plan["Additional profiles"].state != "ready"
    assert plan["Share a project you're proud of (links welcome)"].state != "ready"
    assert plan["GitHub / Portfolio / Twitter"].value == "https://github.com/morgan-example"


def test_g5_the_year_in_school_is_never_answered_with_the_school() -> None:
    plan = _plan(_field("year", "text", "What year of school are you in?"),
                 _field("standing", "select-one", "Current class standing", options=("Freshman", "Sophomore", "Junior", "Senior")))
    assert plan["What year of school are you in?"].value != "Example University"
    assert plan["What year of school are you in?"].state != "ready"
    assert plan["Current class standing"].state != "ready"


def test_g6_an_unticked_optional_opt_in_is_left_untouched_and_a_pre_ticked_one_is_unticked() -> None:
    from playwright.sync_api import sync_playwright
    from applypilot.copilot.service import _already_unticked
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content('<label><input id="a" type="checkbox"> Contact me about future opportunities</label>'
                         '<label><input id="b" type="checkbox" checked> Keep my data for future roles</label>')
        engine = AutofillEngine(page, AutofillSettings(dry_run=False))
        fields = {f.field_id: f for f in engine.discover()}
        unticked, ticked = (next(f for f in fields.values() if f.selector.endswith(name)) for name in ("a", "b"))
        assert _already_unticked(engine, unticked) is True    # the fill loop skips this write
        assert _already_unticked(engine, ticked) is False     # this one is still written False
        assert engine._write(ticked, False).status.name == "FILLED"
        browser.close()


DELAYED_MULTI = """
<div class="field"><label for="langs">Which languages do you speak fluently?</label>
  <div class="select__control"><div class="select__value-container"></div>
    <input id="langs" role="combobox" aria-multiselectable="true" aria-autocomplete="list" aria-expanded="false"></div></div>
<script>
const wire = input => {
  const open = () => {
    if (document.querySelector('[role=listbox]')) return;
    const menu = document.createElement('div');
    menu.setAttribute('role', 'listbox');
    for (const name of ['English', 'French']) {
      const option = document.createElement('div');
      option.setAttribute('role', 'option');
      option.textContent = name;
      option.addEventListener('click', () => {
        menu.remove();
        // The control re-renders 300 ms after the choice: a new element, with the chip.
        setTimeout(() => {
          const old = document.querySelector('.select__control');
          const next = old.cloneNode(true);
          next.querySelector('.select__value-container').innerHTML = '<div class="select__multi-value" data-multi-value>' + name + '</div>';
          old.replaceWith(next);
          wire(next.querySelector('input'));
        }, 300);
      });
      menu.append(option);
    }
    input.closest('.field').append(menu);
    input.setAttribute('aria-expanded', 'true');
  };
  input.addEventListener('keydown', open);
  input.addEventListener('mousedown', open);
};
wire(document.querySelector('#langs'));
</script>"""


def test_g7_a_multi_select_that_re_renders_after_the_choice_is_still_verified() -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(DELAYED_MULTI)
        engine = AutofillEngine(page, AutofillSettings(dry_run=False, render_timeout_ms=1_500))
        field = next(f for f in engine.discover() if f.control_type == "multi-select")
        action = engine._write(field, ["English"])
        assert (action.status.name, action.observed) == ("FILLED", ["English"])
        browser.close()


def _us_only(**authorization):
    """The applicant's facts as A12 assumes: United States citizenship, residence and work authorization only."""
    return PROFILE.model_copy(update={
        "work_authorization": PROFILE.work_authorization.model_copy(update={"countries": ["United States"], **authorization}),
        "screening": PROFILE.screening.model_copy(update={"citizenships": ["United States"]})})


def test_g8_a12_a_named_non_us_country_is_keyed_from_his_own_country_facts() -> None:
    def answer(label, profile=None, options=("Yes", "No")):
        plan = FormAssistant().plan([_field("q", "select-one", label, options=options)], profile or _us_only(), JOB)
        return plan.fields[0].value
    assert answer("Will you now or in the future require sponsorship to work in Canada?") == "Yes"
    assert answer("Are you authorized to work in Canada?") == "No"
    assert answer("Do you have the right to work in the United Kingdom?") == "No"
    assert answer("Are you eligible to work in Canada?") == "No"
    assert answer("Are you a citizen of Canada?") == "No"
    # A question naming the United States, or no country, is unchanged (section 3).
    assert answer("Will you require sponsorship to work in the United States?") == "No"
    assert answer("Are you authorized to work in the United States?") == "Yes"
    # Authorization recorded in that country decides it instead.
    both = _us_only(countries=["United States", "Canada"])
    assert answer("Will you now or in the future require sponsorship to work in Canada?", both) == "No"
    assert answer("Are you authorized to work in Canada?", both) == "Yes"


def test_a13_how_you_heard_takes_the_first_real_option_and_never_claims_a_referrer() -> None:
    def answer(options, control="select-one", label="How did you hear about this job?"):
        return FormAssistant().plan([_field("q", control, label, options=options)], PROFILE, JOB).fields[0].value
    assert answer(("Select...", "Job board", "LinkedIn")) == "Job board"
    assert answer(("--", "Company website", "Other")) == "Company website"
    assert answer(("Employee Referral", "LinkedIn", "Other")) == "LinkedIn"
    assert answer(("Conference", "LinkedIn"), label="Referral source") == "Conference"
    assert answer(("Employee referral", "Referred by a friend")) is None
    assert answer(("Agency or Non-Example Recruiter", "Company blog", "LinkedIn")) == "Company blog"
    assert answer(("A personal contact at Example told me about the opportunity", "Example's Internal Job Board (Grow)",
                   "Word of mouth", "Family member", "Example careers site")) == "Example careers site"


def test_suggest_without_a_configured_model_keeps_offline_drafts_instead_of_failing(monkeypatch) -> None:
    """The benchmark's approval pass died on every posting when no LLM was configured (overnight sweep, 11-01)."""
    import applypilot.llm as llm
    from applypilot.answers import AnswerBank, AnswerService
    for name in ("GEMINI_API_KEY", "OPENAI_API_KEY", "LLM_URL", "APPLYPILOT_KEYCHAIN"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(llm, "_instance", None)
    fields = [_field("why", "textarea", "Why do you want to join Example Co?"),
              _field("odd", "text", "What is your favorite internal tool at Example Co?")]
    plan = FormAssistant().plan(fields, PROFILE, JOB)
    suggested = FormAssistant.suggest(plan, AnswerService(AnswerBank()), PROFILE)
    assert len(suggested.fields) == 2  # no RuntimeError, and the plan is intact
