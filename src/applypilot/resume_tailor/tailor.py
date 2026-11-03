# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Choose and order the applicant's own résumé content for one posting.

What may change: the order of bullets within an entry, the order of projects
and activities, the order of items within a skills line, which of the
applicant's stored wordings a bullet uses, and which low-relevance units are
left out to keep one page. What never changes: any word of any unit, the order
of jobs and schools (they stay as the applicant dated them), and the name and
contact line. Every rendered string is checked against the source before a
PDF is written.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .posting import Posting
from .rank import MODEL_ID, WEIGHTS, WEIGHTS_WITHOUT_MODEL, Ranker, Score, load_embedder, terms
from .render import Rendered, render_one_page
from .source import Bullet, Entry, ResumeSource, Section, SectionKind, SkillLine

TAILOR_VERSION = 2
MAX_BULLETS_PER_ENTRY = 4
# How much a unit in each kind of section is worth keeping, relative to its relevance.
_KEEP_WEIGHT = {
    SectionKind.EXPERIENCE: 1.3, SectionKind.PROJECTS: 1.0, SectionKind.EDUCATION: 0.9,
    SectionKind.ACTIVITIES: 0.8, SectionKind.OTHER: 0.7, SectionKind.SKILLS: 1.0,
}
# Entries in these sections keep the applicant's (chronological) order.
_FIXED_ENTRY_ORDER = {SectionKind.EXPERIENCE, SectionKind.EDUCATION, SectionKind.OTHER}


@dataclass
class _BulletChoice:
    uid: str
    source_index: int
    bullet: Bullet
    wording: int  # 0 = the bullet's text, n = its n-th stored variant
    score: Score

    @property
    def text(self) -> str:
        return self.bullet.text if self.wording == 0 else self.bullet.variants[self.wording - 1]


@dataclass
class _EntryChoice:
    uid: str
    source_index: int
    entry: Entry
    score: float
    header: Score | None
    bullets: list[_BulletChoice] = field(default_factory=list)


@dataclass
class _SectionChoice:
    section: Section
    entries: list[_EntryChoice] = field(default_factory=list)
    skills: list[tuple[SkillLine, list[str], list[str], dict[str, float]]] = field(default_factory=list)


@dataclass(frozen=True)
class Tailoring:
    resume: ResumeSource
    rendered: Rendered
    record: dict[str, Any]


def _plan(source: ResumeSource, ranker: Ranker) -> list[_SectionChoice]:
    texts: list[str] = []
    for section in source.sections:
        for entry in section.entries:
            texts.append(" ".join([entry.heading, *entry.details]))
            for bullet in entry.bullets:
                texts += [bullet.text, *bullet.variants]
        for line in section.skills:
            texts += line.items
    unique = list(dict.fromkeys(texts))
    scores = dict(zip(unique, ranker.score_many(unique)))

    plan: list[_SectionChoice] = []
    for s_index, section in enumerate(source.sections):
        choice = _SectionChoice(section)
        for e_index, entry in enumerate(section.entries):
            bullets = []
            for b_index, bullet in enumerate(entry.bullets):
                wordings = [bullet.text, *bullet.variants]
                best = max(range(len(wordings)), key=lambda i: (scores[wordings[i]].total, -i))
                bullets.append(_BulletChoice(f"s{s_index}.e{e_index}.b{b_index}", b_index, bullet, best,
                                             scores[wordings[best]]))
            bullets.sort(key=lambda item: (not item.bullet.pinned, -item.score.total, item.source_index))
            header_text = " ".join([entry.heading, *entry.details])
            header = scores.get(header_text) if header_text.strip() else None
            values = [item.score.total for item in bullets]
            # A project's header carries its tech stack, so it counts for almost a third.
            score = (0.55 * max(values) + 0.15 * sum(values) / len(values) if values else 0.0) \
                + 0.3 * (header.total if header else 0.0)
            choice.entries.append(_EntryChoice(f"s{s_index}.e{e_index}", e_index, entry, round(score, 4), header,
                                               bullets))
        if section.kind not in _FIXED_ENTRY_ORDER:
            choice.entries.sort(key=lambda item: (-item.score, item.source_index))
        for line in section.skills:
            mentioned = [item for item in line.items if item in ranker.named]
            item_scores = {item: (1.0 + scores[item].total if item in mentioned else scores[item].total)
                           for item in line.items}
            ordered = sorted(line.items, key=lambda item: (-item_scores[item], line.items.index(item)))
            choice.skills.append((line, ordered, mentioned, item_scores))
        plan.append(choice)
    return plan


def _drop_order(plan: list[_SectionChoice]) -> list[str]:
    """Units that may go to keep one page, least worth keeping first."""
    candidates: list[tuple[float, str]] = []
    for choice in plan:
        weight = _KEEP_WEIGHT[choice.section.kind]
        for rank, entry in enumerate(choice.entries):
            whole_entry_droppable = choice.section.kind in {SectionKind.PROJECTS, SectionKind.ACTIVITIES} and rank > 0
            if whole_entry_droppable and not any(item.bullet.pinned for item in entry.bullets):
                candidates.append((entry.score * weight * 0.9, entry.uid))
            keep_first = 1 if entry.entry.heading else 0
            for position, item in enumerate(entry.bullets):
                if item.bullet.pinned or position < keep_first:
                    continue
                candidates.append((item.score.total * weight - 0.01 * position, item.uid))
    return [uid for _value, uid in sorted(candidates)]


def _assemble(source: ResumeSource, plan: list[_SectionChoice], dropped: frozenset[str]) -> ResumeSource:
    sections = []
    for choice in plan:
        entries = []
        for entry in choice.entries:
            if entry.uid in dropped:
                continue
            kept = [item for item in entry.bullets if item.uid not in dropped][:MAX_BULLETS_PER_ENTRY]
            if entry.entry.bullets and not kept and not entry.entry.heading:
                continue
            entries.append(Entry(heading=entry.entry.heading, dates=entry.entry.dates,
                                 details=list(entry.entry.details), bullets=[Bullet(text=item.text) for item in kept]))
        skills = [SkillLine(label=line.label, items=ordered) for line, ordered, _m, _s in choice.skills]
        sections.append(Section(title=choice.section.title, kind=choice.section.kind, entries=entries, skills=skills))
    return ResumeSource(name=source.name, contact=list(source.contact), sections=sections)


def unsourced_strings(tailored: ResumeSource, source: ResumeSource) -> list[str]:
    """Strings in the tailored résumé that are not, verbatim, the applicant's own."""
    allowed = set(source.texts())
    return [text for text in tailored.texts() if text not in allowed]


def _score_json(score: Score | None) -> dict[str, Any] | None:
    if score is None:
        return None
    return {"total": score.total, "semantic": score.semantic, "keyword": score.keyword,
            "matched": list(score.matched), "named_in_posting": list(score.named), "evidence": score.evidence}


def _lead_relevance(plan: list[_SectionChoice], ordered: bool) -> float:
    """Mean relevance of what a reader sees first in each entry, in source order or tailored order."""
    leads = []
    for choice in plan:
        if choice.section.kind == SectionKind.SKILLS:
            continue
        for entry in choice.entries:
            if not entry.bullets:
                continue
            first = entry.bullets[0] if ordered else min(entry.bullets, key=lambda item: item.source_index)
            leads.append(first.score.total)
    return round(sum(leads) / len(leads), 4) if leads else 0.0


def tailor(source: ResumeSource, posting: Posting, *, semantic: bool = True, model_dir: Path | None = None,
           render_timeout: float = 60.0) -> Tailoring:
    """Tailor ``source`` to ``posting`` and render one page. Raises on any failure."""
    if not posting.segments:
        raise ValueError("the posting has no text to tailor against")
    embedder, reason = load_embedder(model_dir) if semantic else (None, "disabled")
    ranker = Ranker(posting, source.texts(), embedder, source.vocabulary())
    plan = _plan(source, ranker)
    drop_order = _drop_order(plan)
    rendered = render_one_page(lambda dropped: _assemble(source, plan, dropped), drop_order, timeout=render_timeout)
    tailored = _assemble(source, plan, frozenset(rendered.dropped))
    foreign = unsourced_strings(tailored, source)
    if foreign:
        raise ValueError(f"refusing to render text that is not in the source: {foreign[:3]}")
    record = _record(source, posting, ranker, plan, rendered, embedder is not None, reason)
    return Tailoring(tailored, rendered, record)


def _record(source: ResumeSource, posting: Posting, ranker: Ranker, plan: list[_SectionChoice], rendered: Rendered,
            semantic: bool, reason: str) -> dict[str, Any]:
    dropped = set(rendered.dropped)
    resume_terms: set[str] = set()
    for text in source.texts():
        resume_terms.update(terms(text))
    top = sorted(ranker.keywords.weights.items(), key=lambda item: -item[1])[:25]
    sections = []
    for choice in plan:
        entries = []
        for rank, entry in enumerate(choice.entries):
            visible = [item for item in entry.bullets if item.uid not in dropped][:MAX_BULLETS_PER_ENTRY]
            entries.append({
                "heading": entry.entry.heading, "dates": entry.entry.dates,
                "position_in_source": entry.source_index, "position_tailored": rank,
                "kept": entry.uid not in dropped, "score": entry.score, "header_score": _score_json(entry.header),
                "bullets": [{
                    "text": item.text, "position_in_source": item.source_index,
                    "kept": entry.uid not in dropped and item in visible,
                    "wording": "source" if item.wording == 0 else f"stored variant {item.wording}",
                    "pinned": item.bullet.pinned, "score": _score_json(item.score),
                } for item in entry.bullets],
            })
        sections.append({
            "title": choice.section.title, "kind": choice.section.kind.value, "entries": entries,
            "skills": [{"label": line.label, "items_in_source": line.items, "items_tailored": ordered,
                        "named_in_posting": mentioned} for line, ordered, mentioned, _s in choice.skills],
        })
    return {
        "tailor_version": TAILOR_VERSION,
        "posting": {"title": posting.title, "company": posting.company, "url": posting.url,
                    "sha256": hashlib.sha256(posting.text.encode()).hexdigest(), "segments": len(posting.segments)},
        "source": {"name": source.name, "sha256": source.digest()},
        "scoring": {
            "semantic": semantic, "model": MODEL_ID if semantic else None,
            "semantic_unavailable_reason": reason or None,
            "weights": WEIGHTS if semantic else WEIGHTS_WITHOUT_MODEL,
            "method": ("MiniLM similarity to the posting's weighted lines, posting-keyword coverage (TF-IDF style), "
                       "and the applicant's skills the posting names outright" if semantic else
                       "posting-keyword coverage (TF-IDF style) and the applicant's skills the posting names outright"),
            "skills_named_in_posting": sorted(ranker.named),
        },
        "posting_keywords": [{"term": term, "weight": round(weight, 3), "on_resume": term in resume_terms}
                             for term, weight in top],
        "lead_relevance": {"source_order": _lead_relevance(plan, False), "tailored_order": _lead_relevance(plan, True)},
        "sections": sections,
        "dropped_for_one_page": sorted(dropped),
        "render": {"pages": 1, "type_scale": rendered.scale, "content_height_px": round(rendered.height_px, 1)},
        "invariant": "every rendered string is verbatim from the source; nothing was written by the tailor",
    }


def cache_key(source: ResumeSource, posting: Posting, semantic: bool) -> str:
    """Same résumé, posting and scorer → same key, folder and PDF bytes."""
    return hashlib.sha256(json.dumps([
        TAILOR_VERSION, source.digest(), posting.title, posting.text, MODEL_ID if semantic else "keywords",
    ]).encode()).hexdigest()[:16]


def output_dir(beside: Path, employer: str, key: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "-", employer.casefold()).strip("-")[:40] or "job"
    return beside / "tailored" / f"{slug}-{key}"


def _write_atomic(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(dir=path.parent, prefix="." + path.name + ".")
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(data)
        os.replace(temporary, path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def write_outputs(result: Tailoring, out_dir: Path, filename: str = "resume.pdf", *,
                  source_path: Path | None = None) -> tuple[Path, Path]:
    """Write the PDF and its ``tailoring.json`` record; returns both paths."""
    pdf_path = out_dir / filename
    _write_atomic(pdf_path, result.rendered.pdf)
    record = dict(result.record)
    record["output"] = {"pdf": str(pdf_path), "sha256": hashlib.sha256(result.rendered.pdf).hexdigest()}
    if source_path is not None:
        record["source"] = {**record["source"], "path": str(source_path)}
    json_path = out_dir / "tailoring.json"
    _write_atomic(json_path, (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode())
    return pdf_path, json_path
