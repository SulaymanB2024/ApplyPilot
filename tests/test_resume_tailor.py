# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Local résumé tailoring: parsing, ranking, one-page rendering, and the upload binding."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from applypilot.autofill import FieldState
from applypilot.copilot.service import FormAssistant, JobContext, load_profile
from applypilot.copilot.settings import CopilotSettings
from applypilot.resume_tailor import hook, load_source, parse_text, read_posting, tailor, write_outputs
from applypilot.resume_tailor.posting import html_to_text, make_posting
from applypilot.resume_tailor.rank import Ranker, default_model_dir, load_embedder, posting_keywords, tokens
from applypilot.resume_tailor.render import page_count, render_one_page
from applypilot.resume_tailor.source import Bullet, Entry, ResumeSource, Section, SectionKind, same_person
from applypilot.resume_tailor.tailor import unsourced_strings
from benchmarks.public_postings.synthetic_documents import synthetic_documents

ROOT = Path(__file__).parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "resume_tailor"
MORGAN = ROOT / "examples" / "resume-tailor" / "morgan-example-resume.json"
POSTING = FIXTURES / "frontend-posting.txt"
JOB_URL = "https://jobs.example.test/frontend-intern"


@pytest.fixture(autouse=True)
def no_local_model(monkeypatch, tmp_path):
    """Keyword scoring only, unless a test asks for the model; never the applicant's own model folder."""
    monkeypatch.setenv("APPLYPILOT_TAILOR_MODEL_DIR", str(tmp_path / "no-model"))
    hook._POSTINGS.clear()
    hook._RESULTS.clear()


def _morgan() -> ResumeSource:
    return load_source(MORGAN)


def _posting():
    return read_posting(str(POSTING), title="Frontend Engineer Intern")


def test_text_layout_parses_into_sections_entries_bullets_and_skills():
    source = parse_text((FIXTURES / "jordan-sample-layout.txt").read_text())
    assert source.name == "JORDAN SAMPLE"
    assert source.contact == ["Denver, CO", "jordan@example.test", "555-010-0199", "example.test"]
    kinds = [(section.title, section.kind) for section in source.sections]
    assert kinds == [("EDUCATION", SectionKind.EDUCATION), ("EXPERIENCE", SectionKind.EXPERIENCE),
                     ("SELECTED PROJECTS", SectionKind.PROJECTS), ("LEADERSHIP & DISTINCTIONS", SectionKind.ACTIVITIES),
                     ("SKILLS", SectionKind.SKILLS)]
    school = source.sections[0].entries[0]
    assert (school.heading, school.dates) == ("Example State University", "Expected May 2028")
    assert school.details == ["School of Engineering | Denver, CO", "Bachelor of Science, Statistics"]
    first_job, second_job = source.sections[1].entries
    assert (first_job.heading, first_job.dates, first_job.details) == (
        "Sample Co. | Denver, CO", "May 2026 - Aug 2026", ["Data Analyst Intern"])
    assert first_job.bullets[0].text == ("Built weekly retention dashboards in SQL and Looker for the growth team, "
                                         "replacing a manual spreadsheet report.")
    assert first_job.bullets[1].text.endswith("into investor-style recommendations.")  # a wrap after a hyphen
    assert second_job.heading == "Campus Radio | Denver, CO" and len(second_job.bullets) == 1
    assert source.sections[2].entries[0].dates == "2026"
    activities = source.sections[3].entries
    assert len(activities) == 1 and activities[0].heading == "" and len(activities[0].bullets) == 2
    skills = source.sections[4].skills
    assert skills[0].label == "Analytics & Tools" and skills[0].items[-1] == "A/B testing"  # wrapped line rejoined
    assert skills[1].items == ["English", "Spanish"]


def test_posting_text_keeps_list_items_and_weights_requirements_over_boilerplate():
    assert html_to_text("<p>Intro</p><ul><li>React &amp; TypeScript</li><li>SQL</li></ul>") == \
        "Intro\nReact & TypeScript\nSQL"
    posting = _posting()
    by_text = {segment.text: segment for segment in posting.segments}
    requirement = by_text["Experience with React, TypeScript and JavaScript."]
    duty = by_text["Ship React components with TypeScript and write end-to-end tests with Playwright."]
    legal = next(text for text in by_text if "equal opportunity" in text)
    assert requirement.weight == 1.0 and requirement.heading == "Requirements"
    assert duty.weight == 0.85
    assert by_text["Next.js experience."].weight == 0.7
    assert by_text[legal].weight <= 0.1 and by_text["Health insurance and 401(k) matching."].weight <= 0.1


def test_a_named_skill_needs_the_postings_own_spelling():
    posting = make_posting("Requirements:\nYou have built ReAct agents in C++ and shipped PYTHON services.",
                           title="Machine Learning Engineer")
    ranker = Ranker(posting, [], None, ["React", "C", "C++", "Python", "Go"])
    assert set(ranker.named) == {"C++", "Python"}  # "ReAct" is not React; "C" inside "C++" is not C
    assert ranker.named_in("Wrote services in Python and C++.") == ["C++", "Python"]
    at_figma = Ranker(make_posting("Requirements:\nPython and SQL. Join Figma!", company="Figma"), [], None,
                      ["Figma", "Python"])
    assert set(at_figma.named) == {"Python"}  # the employer's own name is not a requirement


def test_short_capitalized_lines_inside_a_requirements_list_stay_requirements():
    posting = make_posting("WHAT YOU'LL NEED\nProficiency in JavaScript and React\nKnack for getting the visuals "
                           "right\nUNITED STATES\n100% medical, dental & vision insurance coverage for you",
                           title="Frontend Engineer")
    weights = {segment.text: segment.weight for segment in posting.segments}
    assert weights["Proficiency in JavaScript and React"] == 1.0
    assert weights["Knack for getting the visuals right"] == 1.0
    assert weights["100% medical, dental & vision insurance coverage for you"] <= 0.1


def test_keywords_skip_the_employer_and_stopwords_and_stem_plurals():
    posting = make_posting("Requirements:\nExperience building dashboards for Acme businesses and analyses.",
                           title="Analyst", company="Acme")
    weights = posting_keywords(posting).weights
    assert "acme" not in weights and "experience" not in weights
    assert "dashboard" in weights and "business" in weights
    assert tokens("processes classes queries") == ["process", "class", "query"]


def test_tailoring_reorders_only_the_applicants_own_units_and_keeps_jobs_in_order():
    source, posting = _morgan(), _posting()
    result = tailor(source, posting)
    record = result.record
    assert record["scoring"]["semantic"] is False  # no model in the test environment: keywords only
    assert unsourced_strings(result.resume, source) == []
    assert page_count(result.rendered.pdf) == 1
    # Jobs and schools keep the applicant's order; the best-matching bullet leads.
    assert [entry.heading for entry in result.resume.sections[1].entries] == ["Example Labs | San Francisco, CA"]
    lead = result.resume.sections[1].entries[0].bullets[0].text
    assert lead.startswith("Wrote React and TypeScript components")
    # Projects are ordered by relevance: the TypeScript reading app comes first.
    assert result.resume.sections[2].entries[0].heading == "Paper Trail | TypeScript, Next.js"
    # Skills the posting names come first in each line; nothing is added.
    languages, _data, tools = result.resume.sections[4].skills
    assert languages.items[:2] == ["TypeScript", "JavaScript"] and sorted(languages.items) == sorted(
        source.sections[4].skills[0].items)
    assert tools.items[:2] in (["React", "Playwright"], ["Playwright", "React"])
    assert record["lead_relevance"]["tailored_order"] > record["lead_relevance"]["source_order"]
    # At most four bullets show per entry; the rest are recorded as not kept.
    shown = [bullet for bullet in record["sections"][1]["entries"][0]["bullets"] if bullet["kept"]]
    assert len(result.resume.sections[1].entries[0].bullets) == len(shown) <= 4


def test_unsourced_strings_catches_any_word_the_applicant_did_not_write():
    source = _morgan()
    altered = source.model_copy(deep=True)
    altered.sections[1].entries[0].bullets[0] = Bullet(text="Led a team of 40 engineers at a Fortune 500 company.")
    assert unsourced_strings(altered, source) == ["Led a team of 40 engineers at a Fortune 500 company."]


def test_a_stored_variant_wording_can_be_chosen_but_never_a_new_one():
    bullet = Bullet(text="Improved internal tooling for the platform group.",
                    variants=["Built React and TypeScript admin tools with Playwright end-to-end tests."])
    entry = Entry(heading="Example Labs", dates="2024 - Present", bullets=[bullet])
    source = ResumeSource(name="Morgan Example",
                          sections=[Section(title="Experience", kind=SectionKind.EXPERIENCE, entries=[entry])])
    result = tailor(source, _posting())
    bullet = result.record["sections"][0]["entries"][0]["bullets"][0]
    assert bullet["wording"] == "stored variant 1"
    assert result.resume.sections[0].entries[0].bullets[0].text == source.sections[0].entries[0].bullets[0].variants[0]


def test_overflow_drops_least_relevant_units_but_never_pinned_ones_and_stays_one_page():
    many = [Bullet(text=f"Maintained an internal finance report number {index} for quarterly planning meetings "
                        f"and wrote its spreadsheet documentation for the operations group.") for index in range(30)]
    many.append(Bullet(text="Kept the office plant schedule.", pinned=True))
    many.append(Bullet(text="Shipped React and TypeScript components with Playwright tests."))
    entries = [Entry(heading=f"Project {index}", dates="2025", bullets=many[index * 4:(index + 1) * 4])
               for index in range(8)]
    entries.append(Entry(heading="Frontend work", dates="2026", bullets=many[30:]))
    source = ResumeSource(name="Morgan Example", sections=[Section(title="Projects", kind=SectionKind.PROJECTS,
                                                                   entries=entries)])
    result = tailor(source, _posting())
    assert result.record["dropped_for_one_page"] or result.rendered.scale < 1.0
    assert page_count(result.rendered.pdf) == 1
    texts = [bullet.text for entry in result.resume.sections[0].entries for bullet in entry.bullets]
    assert "Kept the office plant schedule." in texts
    assert result.resume.sections[0].entries[0].heading == "Frontend work"


def test_same_content_gives_the_same_pdf_bytes():
    first, second = tailor(_morgan(), _posting()), tailor(_morgan(), _posting())
    assert first.rendered.pdf == second.rendered.pdf


def test_rendering_works_while_the_caller_holds_sync_playwright():
    from playwright.sync_api import sync_playwright
    source = _morgan()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            rendered = render_one_page(lambda _dropped: source, [])
        finally:
            browser.close()
    assert page_count(rendered.pdf) == 1


def test_the_names_must_match_before_a_source_is_used():
    assert same_person(_morgan(), "Morgan Example") and same_person(_morgan(), "Morgan Q. Example")
    assert not same_person(_morgan(), "Sam Other")


def _documents(tmp_path: Path, with_source: bool = True):
    resume, cover = synthetic_documents(tmp_path)
    if with_source:
        shutil.copy(MORGAN, Path(resume.path).with_suffix(".json"))
    return resume, cover


def _job(description: str | None = None) -> JobContext:
    return JobContext(JOB_URL, "Example Co", "Frontend Engineer Intern",
                      description=POSTING.read_text() if description is None else description)


def test_hook_tailors_only_a_resume_with_its_own_source_and_the_applicants_name(tmp_path):
    resume, cover = _documents(tmp_path / "with")
    tailored = hook.tailored_variant(resume, url=JOB_URL, title="Frontend Engineer Intern",
                                     description=POSTING.read_text(), employer="Example Co",
                                     applicant_name="Morgan Example")
    assert tailored.path != resume.path and Path(tailored.path).name == Path(resume.path).name
    record = json.loads((Path(tailored.path).parent / "tailoring.json").read_text())
    assert record["output"]["sha256"] and record["source"]["path"].endswith("morgan-example-resume.json")
    assert hook.tailored_variant(cover, url=JOB_URL, title="", description=POSTING.read_text(), employer="",
                                 applicant_name="Morgan Example") == cover
    bare, _ = _documents(tmp_path / "bare", with_source=False)  # the benchmark's synthetic résumé alone
    assert hook.tailored_variant(bare, url=JOB_URL, title="", description=POSTING.read_text(), employer="",
                                 applicant_name="Morgan Example") == bare
    other, _ = _documents(tmp_path / "other")
    assert hook.tailored_variant(other, url=JOB_URL, title="", description=POSTING.read_text(), employer="",
                                 applicant_name="Sam Other") == other


def test_hook_falls_back_to_the_base_resume_on_any_failure(tmp_path, monkeypatch):
    resume, _ = _documents(tmp_path)
    no_posting = hook.tailored_variant(resume, url="not a url", title="", description="short", employer="",
                                       applicant_name="Morgan Example")
    assert no_posting == resume

    def broken(*_args, **_kwargs):
        raise RuntimeError("renderer crashed")
    monkeypatch.setattr(hook, "tailor", broken)
    hook._RESULTS.clear()
    assert hook.tailored_variant(resume, url=JOB_URL, title="", description=POSTING.read_text(), employer="",
                                 applicant_name="Morgan Example") == resume


def test_the_plan_uploads_the_tailored_resume_and_the_setting_turns_it_off(tmp_path):
    applicant = ROOT / "benchmarks" / "public_postings" / "synthetic-applicant-v3.json"
    profile = load_profile(json.loads(applicant.read_text()))
    documents = _documents(tmp_path)
    field = FieldState("resume", JOB_URL, "#resume", "input", "file", "Resume/CV", True)
    plan = FormAssistant().plan([field], profile, _job(), documents=documents)
    upload = plan.fields[0]
    assert upload.state == "ready" and "/tailored/" in str(upload.value)
    assert plan.documents["resume"]["path"] == str(Path(upload.value).resolve())
    again = FormAssistant().plan([field], profile, _job(), documents=documents)
    # A rebuilt plan binds the same file, so an approval of the first plan still holds.
    assert again.documents["resume"]["sha256"] == plan.documents["resume"]["sha256"]
    untailored = FormAssistant(settings=CopilotSettings(tailor_resume=False))
    off = untailored.plan([field], profile, _job(), documents=documents)
    assert off.fields[0].value == str(Path(documents[0].path).resolve())


def test_cli_writes_the_pdf_and_record(tmp_path):
    from typer.testing import CliRunner

    from applypilot.cli import app
    out = tmp_path / "out"
    result = CliRunner().invoke(app, ["resume", "tailor", str(POSTING), "--resume", str(MORGAN), "--out", str(out),
                                      "--title", "Frontend Engineer Intern", "--keywords-only"])
    assert result.exit_code == 0, result.output
    assert (out / "morgan-example-resume.pdf").is_file() and (out / "tailoring.json").is_file()
    assert "lead-bullet relevance" in result.output


def test_write_outputs_records_the_pdf_hash(tmp_path):
    result = tailor(_morgan(), _posting())
    pdf, record = write_outputs(result, tmp_path, "resume.pdf")
    import hashlib
    assert json.loads(record.read_text())["output"]["sha256"] == hashlib.sha256(pdf.read_bytes()).hexdigest()


def test_semantic_scores_when_the_pinned_model_is_installed(monkeypatch):
    import os
    monkeypatch.delenv("APPLYPILOT_TAILOR_MODEL_DIR")
    directory = Path(os.environ.get("APPLYPILOT_TEST_TAILOR_MODEL_DIR", str(default_model_dir())))
    embedder, reason = load_embedder(directory)
    if embedder is None:
        pytest.skip(f"local model not installed: {reason}")
    posting = _posting()
    ranker = Ranker(posting, _morgan().texts(), embedder)
    near, far = ranker.score_many(["Built accessible React interfaces in TypeScript.",
                                   "Volunteer tutor, weekly maths sessions at a local school."])
    assert near.semantic is not None and near.total > far.total
    result = tailor(_morgan(), posting, model_dir=directory)
    assert result.record["scoring"]["semantic"] is True and unsourced_strings(result.resume, _morgan()) == []


def test_a_live_fill_attaches_the_tailored_pdf_while_playwright_holds_the_thread(tmp_path):
    from playwright.sync_api import sync_playwright

    from applypilot.autofill import AutofillSettings
    applicant = ROOT / "benchmarks" / "public_postings" / "synthetic-applicant-v3.json"
    profile = load_profile(json.loads(applicant.read_text()))
    documents = _documents(tmp_path)
    form = Path(__file__).parent / "fixtures" / "forms" / "upload_inputs.html"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_page()
            page.route("**/*", lambda route: route.abort() if route.request.url.startswith(("http://", "https://"))
                       else route.continue_())
            page.goto(form.as_uri())
            job = _job()
            output = FormAssistant().run(page, profile, job, documents=documents, settings=AutofillSettings(
                dry_run=False, allow_file_uploads=True, fill_all_pages=False))
            attached = page.locator("#ashby-resume").evaluate("el => [el.files[0].name, el.files[0].size]")
        finally:
            browser.close()
    tailored = next(Path(tmp_path).glob("tailored/*/morgan-example-resume.pdf"))
    assert attached == [tailored.name, tailored.stat().st_size]
    assert tailored.read_bytes() != Path(documents[0].path).read_bytes()
    assert any(item.get("status") == "filled" for item in output["actions"])


def _http_error(url: str, code: int):
    import urllib.error
    return urllib.error.HTTPError(url, code, "gone", {}, None)


def test_a_closed_posting_is_reported_not_tailored_against_the_careers_page(monkeypatch):
    from applypilot.resume_tailor import posting as module

    def closed_greenhouse(url, *, timeout, accept):
        raise _http_error(url, 404)
    monkeypatch.setattr(module, "_open", closed_greenhouse)
    with pytest.raises(module.PostingUnavailable):
        module.fetch_posting("https://job-boards.greenhouse.io/example/jobs/123")

    def redirected(url, *, timeout, accept):
        return b"<title>Careers at Example</title>" + b"<p>Join us.</p>" * 100, "https://example.test/careers/"
    monkeypatch.setattr(module, "_open", redirected)
    with pytest.raises(module.PostingUnavailable, match="redirects"):
        module.fetch_posting("https://example.test/careers/jobs/123")

    def ashby_board(url, *, timeout, accept):
        return json.dumps({"jobs": [{"id": "other", "jobUrl": "", "descriptionPlain": "x" * 300}]}).encode(), url
    monkeypatch.setattr(module, "_open", ashby_board)
    with pytest.raises(module.PostingUnavailable, match="no longer lists"):
        module.fetch_posting("https://jobs.ashbyhq.com/example/0b0b0b0b-1111-2222-3333-444444444444")


def test_a_closed_posting_uploads_the_base_resume(tmp_path, monkeypatch):
    from applypilot.resume_tailor import posting as module

    def closed(url, *, timeout, accept):
        raise _http_error(url, 404)
    monkeypatch.setattr(module, "_open", closed)
    resume, _ = _documents(tmp_path)
    assert hook.tailored_variant(resume, url="https://job-boards.greenhouse.io/example/jobs/123", title="",
                                 description="", employer="Example", applicant_name="Morgan Example") == resume


def test_a_skill_that_is_a_word_of_the_employers_name_is_not_named():
    posting = make_posting("Requirements:\nPython and SQL. Figma is where teams design.", company="Figma, Inc.")
    assert set(Ranker(posting, [], None, ["Figma", "Python", "SQL"]).named) == {"Python", "SQL"}
