# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Before/after résumé tailoring on public postings, with the fictional applicant only.

    python scripts/resume_tailor_demo.py --out /tmp/tailor-demo URL [URL ...]

Each posting goes through the real upload path: ``FormAssistant.plan`` with a
résumé file field, the v3 fictional applicant, and the benchmark's synthetic
résumé PDF with the fictional source (examples/resume-tailor) beside it. Nothing
is filled, typed or sent anywhere; postings are read from public JSON APIs.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from applypilot.autofill import FieldState  # noqa: E402
from applypilot.copilot.service import FormAssistant, JobContext, load_profile  # noqa: E402
from applypilot.resume_tailor.posting import fetch_posting  # noqa: E402
from applypilot.resume_tailor.render import render_one_page  # noqa: E402
from applypilot.resume_tailor.source import Bullet, Entry, ResumeSource, Section, load_source  # noqa: E402
from applypilot.resume_tailor.tailor import MAX_BULLETS_PER_ENTRY  # noqa: E402
from benchmarks.public_postings.synthetic_documents import synthetic_documents  # noqa: E402

SOURCE = ROOT / "examples" / "resume-tailor" / "morgan-example-resume.json"
APPLICANT = ROOT / "benchmarks" / "public_postings" / "synthetic-applicant-v3.json"


def _untailored(source: ResumeSource, dropped: frozenset[str]) -> ResumeSource:
    """The same source cut to one page without a posting: its own order, last units dropped first."""
    sections = []
    for s, section in enumerate(source.sections):
        entries = []
        for e, entry in enumerate(section.entries):
            if f"s{s}.e{e}" in dropped:
                continue
            bullets = [Bullet(text=b.text) for i, b in enumerate(entry.bullets) if f"s{s}.e{e}.b{i}" not in dropped]
            entries.append(Entry(heading=entry.heading, dates=entry.dates, details=list(entry.details),
                                 bullets=bullets[:MAX_BULLETS_PER_ENTRY]))
        sections.append(Section(title=section.title, kind=section.kind, entries=entries, skills=list(section.skills)))
    return ResumeSource(name=source.name, contact=list(source.contact), sections=sections)


def _untailored_drop_order(source: ResumeSource) -> list[str]:
    order = []
    for s in reversed(range(len(source.sections))):
        for e in reversed(range(len(source.sections[s].entries))):
            entry = source.sections[s].entries[e]
            order += [f"s{s}.e{e}.b{i}" for i in reversed(range(1, len(entry.bullets)))]
            if e > 0 and source.sections[s].kind.value in {"projects", "activities"}:
                order.append(f"s{s}.e{e}")
    return order


def _png(pdf: Path) -> Path | None:
    if shutil.which("sips") is None:
        return None
    png = pdf.with_suffix(".png")
    subprocess.run(["sips", "-s", "format", "png", "-Z", "1300", str(pdf), "--out", str(png)],
                   check=False, capture_output=True)
    return png if png.is_file() else None


def _ats(url: str) -> str:
    host = urlsplit(url).netloc
    return next((name for key, name in (("greenhouse", "Greenhouse"), ("lever", "Lever"), ("ashby", "Ashby"))
                 if key in host), host)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("urls", nargs="+")
    args = parser.parse_args()
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)

    resume, cover = synthetic_documents(out / "documents")
    shutil.copy(SOURCE, Path(resume.path).with_suffix(".json"))
    source = load_source(SOURCE)
    profile = load_profile(json.loads(APPLICANT.read_text()))

    baseline = render_one_page(lambda dropped: _untailored(source, dropped), _untailored_drop_order(source))
    baseline_pdf = out / "before-untailored.pdf"
    baseline_pdf.write_bytes(baseline.pdf)
    _png(baseline_pdf)

    summary = []
    for url in args.urls:
        posting = fetch_posting(url)
        field = FieldState("resume", url, "#resume", "input", "file", "Resume/CV", True)
        job = JobContext(url, posting.company, posting.title, description=posting.text)
        plan = FormAssistant().plan([field], profile, job, documents=(resume, cover))
        bound = plan.documents.get("resume", {})
        tailored_pdf = Path(bound.get("path", resume.path))
        if tailored_pdf == Path(resume.path).resolve():
            summary.append({"url": url, "title": posting.title, "result": "base résumé (tailoring fell back)"})
            continue
        record = json.loads((tailored_pdf.parent / "tailoring.json").read_text())
        png = _png(tailored_pdf)
        experience = next(s for s in record["sections"] if s["kind"] == "experience")["entries"][0]
        projects = next(s for s in record["sections"] if s["kind"] == "projects")["entries"]
        skills = next(s for s in record["sections"] if s["kind"] == "skills")["skills"]
        summary.append({
            "url": url, "ats": _ats(url), "company": posting.company, "title": posting.title,
            "plan_upload": bound, "png": str(png) if png else None, "semantic": record["scoring"]["semantic"],
            "posting_keywords": [k["term"] for k in record["posting_keywords"][:10]],
            "keywords_on_resume": [k["term"] for k in record["posting_keywords"] if k["on_resume"]],
            "lead_relevance": record["lead_relevance"],
            "experience_bullets_shown": [b["text"] for b in experience["bullets"] if b["kept"]],
            "experience_bullets_left_out": [b["text"] for b in experience["bullets"] if not b["kept"]],
            "project_order": [p["heading"] for p in projects if p["kept"]],
            "projects_left_out": [p["heading"] for p in projects if not p["kept"]],
            "skills_first": {line["label"]: line["items_tailored"][:4] for line in skills},
            "named_in_posting": sorted({item for line in skills for item in line["named_in_posting"]}),
            "dropped_for_one_page": len(record["dropped_for_one_page"]),
        })
    report = {"applicant": "Morgan Example (fictional, synthetic-applicant-v3)", "source": str(SOURCE.relative_to(ROOT)),
              "before": {"pdf": str(baseline_pdf), "note": "same source, its own order, cut to one page"},
              "postings": summary}
    (out / "summary.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
