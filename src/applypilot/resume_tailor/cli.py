# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""``applypilot resume``: tailor the résumé to a posting, locally."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer

resume_app = typer.Typer(help="Tailor your résumé to a posting with local models only (no hosted API).")


def _source_path(resume: Optional[Path]) -> Path:
    from applypilot import config

    from .source import source_for_document

    candidate = resume or config.RESUME_PDF_PATH
    if candidate.suffix.casefold() == ".pdf":
        found = source_for_document(candidate)
        if found is None:
            raise typer.BadParameter(f"no {candidate.stem}.json or {candidate.stem}.txt beside {candidate}")
        return found
    if not candidate.is_file():
        raise typer.BadParameter(f"{candidate} does not exist")
    return candidate


@resume_app.command("tailor")
def tailor_command(
    posting: str = typer.Argument(..., help="Posting URL, a .txt/.html/.json file, or '-' to read text from stdin."),
    resume: Optional[Path] = typer.Option(
        None, "--resume", help="résumé PDF (its same-stem .json/.txt is the source), "
        "or the .json/.txt source itself. Default: your resume.pdf."),
    title: str = typer.Option("", "--title", help="Job title, when the posting text does not carry one."),
    out: Optional[Path] = typer.Option(
        None, "--out", help="Output folder. Default: tailored/<employer>-<key> beside the résumé."),
    keywords_only: bool = typer.Option(False, "--keywords-only", help="Skip the embedding model; keyword scores only."),
) -> None:
    """Write a tailored one-page PDF and tailoring.json (what was chosen, and why)."""
    import sys

    from rich.console import Console

    from .posting import PostingUnavailable, make_posting, read_posting
    from .source import load_source
    from .tailor import cache_key, output_dir, tailor, write_outputs

    console = Console()
    source_path = _source_path(resume)
    source = load_source(source_path)
    try:
        job = make_posting(sys.stdin.read(), title=title) if posting == "-" else read_posting(posting, title=title)
    except PostingUnavailable as exc:
        console.print(f"[red]Not tailored:[/red] {exc}. Your base résumé is unchanged.")
        raise typer.Exit(1) from exc
    result = tailor(source, job, semantic=not keywords_only)
    if out is None:
        key = cache_key(source, job, result.record["scoring"]["semantic"])
        out = output_dir(source_path.parent, job.company or job.title, key)
    filename = (resume.name if resume is not None and resume.suffix.casefold() == ".pdf" else source_path.stem + ".pdf")
    pdf_path, json_path = write_outputs(result, out, filename, source_path=source_path)
    record = result.record
    scoring = record["scoring"]
    console.print(f"[bold]{job.title or 'posting'}[/bold] {('at ' + job.company) if job.company else ''}")
    console.print(f"scoring: {'MiniLM + keywords' if scoring['semantic'] else 'keywords only'}"
                  + (f" ({scoring['semantic_unavailable_reason']})" if scoring["semantic_unavailable_reason"] else ""))
    covered = [item["term"] for item in record["posting_keywords"] if item["on_resume"]]
    console.print(f"posting keywords already on your résumé: {', '.join(covered[:12]) or 'none'}")
    lead = record["lead_relevance"]
    console.print(f"lead-bullet relevance: {lead['source_order']:.3f} in your order "
                  f"→ {lead['tailored_order']:.3f} tailored")
    if record["dropped_for_one_page"]:
        console.print(f"left out to keep one page: {len(record['dropped_for_one_page'])} unit(s)")
    console.print(f"PDF:  {pdf_path}\nJSON: {json_path}")


@resume_app.command("import")
def import_command(
    source: Optional[Path] = typer.Option(None, "--from", help="résumé text layout. Default: your resume.txt."),
    out: Optional[Path] = typer.Option(None, "--out", help="Default: resume.json beside the text file."),
    force: bool = typer.Option(False, "--force", help="Overwrite an existing JSON source."),
) -> None:
    """Turn resume.txt into an editable resume.json (add bullets and your own alternative wordings there)."""
    from applypilot import config

    from .source import parse_text

    text_path = source or config.RESUME_PATH
    target = out or text_path.with_suffix(".json")
    if target.exists() and not force:
        raise typer.BadParameter(f"{target} exists; pass --force to replace it")
    parsed = parse_text(text_path.read_text(encoding="utf-8"))
    target.write_text(json.dumps(parsed.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    typer.echo(f"wrote {target}: {sum(len(s.entries) for s in parsed.sections)} entries, "
               f"{sum(len(e.bullets) for s in parsed.sections for e in s.entries)} bullets")


@resume_app.command("model")
def model_command(
    directory: Optional[Path] = typer.Option(None, "--dir", help="Default: <APP_DIR>/models/all-MiniLM-L6-v2."),
) -> None:
    """Download the pinned local embedding model (about 23.5 MB) and check its SHA-256."""
    from .rank import MODEL_ID, fetch_model, load_embedder

    path = fetch_model(directory)
    embedder, reason = load_embedder(path)
    typer.echo(f"{MODEL_ID} ready in {path}" if embedder else f"model files are in {path}, but: {reason}")
