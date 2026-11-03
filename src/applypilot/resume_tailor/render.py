# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One-page résumé PDFs through headless Chromium (already an ApplyPilot dependency).

Rendering runs on its own thread with its own Playwright instance, so it works
while a filling run holds the sync Playwright API on the calling thread. The
PDF's dates and file ID are normalized, so the same content gives the same bytes
and a plan's document hash stays valid when a plan is rebuilt.
"""
from __future__ import annotations

import hashlib
import html
import re
import threading
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from .source import ResumeSource, SectionKind

PAGE_HEIGHT_PX = 1056  # US Letter, 11in at 96 CSS px per inch
MIN_SCALE = 0.86

_CSS = """
@page { size: Letter; margin: 0; }
html, body { margin: 0; padding: 0; background: #fff; }
body { font-family: Arial, "Liberation Sans", Helvetica, sans-serif; color: #000;
       font-size: calc(9pt * var(--s)); line-height: 1.17; -webkit-print-color-adjust: exact; }
main { width: 8.5in; box-sizing: border-box; padding: 0.42in 0.6in 0.4in 0.55in; }
h1 { font-size: calc(15.5pt * var(--s)); text-align: center; margin: 0; line-height: 1.1; }
.contact { text-align: center; margin: 1pt 0 0; }
h2 { font-size: calc(9pt * var(--s)); text-transform: uppercase; margin: calc(4pt * var(--s)) 0 calc(2.5pt * var(--s));
     padding-bottom: 1pt; border-bottom: 0.75pt solid #000; }
.entry { margin-top: calc(2.5pt * var(--s)); }
.head { display: flex; justify-content: space-between; gap: 12pt; font-weight: bold; }
.head .dates { white-space: nowrap; }
.detail { margin: 1pt 0 0; }
.detail.first { font-style: italic; }
ul { list-style: none; margin: 1pt 0 0; padding: 0 0 0 1pt; }
li { padding-left: 9pt; text-indent: -6pt; margin: 0 0 calc(0.8pt * var(--s)); }
li::before { content: "\\2022\\00a0"; }
.skills p { margin: 0 0 1pt; }
.skills b { font-weight: bold; }
"""


def build_html(resume: ResumeSource, scale: float = 1.0) -> str:
    e = html.escape
    parts = [f"<!doctype html><html><head><meta charset='utf-8'><title>{e(resume.name)}</title>",
             f"<style>:root{{--s:{scale:.3f}}}{_CSS}</style></head><body><main>",
             f"<h1>{e(resume.name)}</h1>"]
    if resume.contact:
        parts.append(f"<div class='contact'>{' | '.join(e(item) for item in resume.contact)}</div>")
    for section in resume.sections:
        if not section.entries and not section.skills:
            continue
        parts.append(f"<section class='{e(section.kind.value)}'><h2>{e(section.title)}</h2>")
        if section.kind == SectionKind.SKILLS:
            parts.append("<div class='skills'>")
            for line in section.skills:
                label = f"<b>{e(line.label)}:</b> " if line.label else ""
                parts.append(f"<p>{label}{e(', '.join(line.items))}</p>")
            parts.append("</div>")
        for entry in section.entries:
            parts.append("<div class='entry'>")
            if entry.heading or entry.dates:
                parts.append(f"<div class='head'><span>{e(entry.heading)}</span>"
                             f"<span class='dates'>{e(entry.dates)}</span></div>")
            for index, detail in enumerate(entry.details):
                parts.append(f"<div class='detail{' first' if index == 0 and entry.heading else ''}'>{e(detail)}</div>")
            if entry.bullets:
                parts.append("<ul>" + "".join(f"<li>{e(bullet.text)}</li>" for bullet in entry.bullets) + "</ul>")
            parts.append("</div>")
        parts.append("</section>")
    parts.append("</main></body></html>")
    return "".join(parts)


def normalize_pdf(data: bytes) -> bytes:
    """Fix creation dates and the file ID in place (same lengths, so offsets stay valid)."""
    def fixed_date(match: re.Match[bytes]) -> bytes:
        template = b"20000101000000"
        digits = iter(template + b"0" * 32)
        return re.sub(rb"\d", lambda _m: bytes([next(digits)]), match.group(0))
    data = re.sub(rb"/(?:CreationDate|ModDate)\s*\(D:[^)]*\)", fixed_date, data)
    body = re.sub(rb"/ID\s*\[\s*<[0-9A-Fa-f]*>\s*<[0-9A-Fa-f]*>\s*\]", b"", data)
    digest = hashlib.sha256(body).hexdigest().upper().encode()

    def fixed_id(match: re.Match[bytes]) -> bytes:
        return re.sub(rb"<([0-9A-Fa-f]*)>", lambda m: b"<" + (digest * 4)[:len(m.group(1))] + b">", match.group(0))
    return re.sub(rb"/ID\s*\[\s*<[0-9A-Fa-f]*>\s*<[0-9A-Fa-f]*>\s*\]", fixed_id, data)


def page_count(data: bytes) -> int:
    counts = [int(value) for value in re.findall(rb"/Type\s*/Pages\b[^>]*?/Count\s+(\d+)", data, re.S)]
    if not counts:
        counts = [int(value) for value in re.findall(rb"/Count\s+(\d+)", data)]
    return max(counts) if counts else len(re.findall(rb"/Type\s*/Page\b(?!s)", data))


@dataclass(frozen=True)
class Rendered:
    pdf: bytes
    html: str
    dropped: tuple[str, ...]
    scale: float
    height_px: float


def _run_on_own_thread(work: Callable[[], Rendered], timeout: float) -> Rendered:
    outcome: dict[str, object] = {}

    def target() -> None:
        try:
            outcome["value"] = work()
        except BaseException as exc:  # handed back to the caller's thread
            outcome["error"] = exc
    thread = threading.Thread(target=target, name="resume-tailor-render", daemon=True)
    thread.start()
    thread.join(timeout)
    if thread.is_alive():
        raise TimeoutError("résumé rendering timed out")
    if "error" in outcome:
        raise outcome["error"]  # type: ignore[misc]
    return outcome["value"]  # type: ignore[return-value]


def render_one_page(assemble: Callable[[frozenset[str]], ResumeSource], drop_order: Sequence[str], *,
                    timeout: float = 60.0) -> Rendered:
    """Fit the résumé on one Letter page: drop units in ``drop_order``, then shrink type to a floor.

    ``assemble`` builds the résumé without the given unit IDs. Dropping stops at
    the first fit; if every droppable unit is gone and it still overflows, the
    type scale steps down to ``MIN_SCALE``. Raises if it cannot fit.
    """
    def work() -> Rendered:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=["--use-mock-keychain", "--password-store=basic"])
            try:
                page = browser.new_page(viewport={"width": 816, "height": PAGE_HEIGHT_PX})
                page.emulate_media(media="print")

                def height(markup: str) -> float:
                    page.set_content(markup, wait_until="load")
                    return float(page.evaluate("document.querySelector('main').getBoundingClientRect().height"))

                dropped: list[str] = []
                scale = 1.0
                markup = build_html(assemble(frozenset()), scale)
                measured = height(markup)
                queue = list(drop_order)
                while measured > PAGE_HEIGHT_PX - 2 and queue:
                    dropped.append(queue.pop(0))
                    markup = build_html(assemble(frozenset(dropped)), scale)
                    measured = height(markup)
                while measured > PAGE_HEIGHT_PX - 2 and scale > MIN_SCALE:
                    scale = round(scale - 0.02, 3)
                    markup = build_html(assemble(frozenset(dropped)), scale)
                    measured = height(markup)
                if measured > PAGE_HEIGHT_PX - 2:
                    raise ValueError("the résumé does not fit on one page even at the smallest type")
                pdf = page.pdf(format="Letter", print_background=True, prefer_css_page_size=True,
                               margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
                pdf = normalize_pdf(pdf)
                if page_count(pdf) != 1:
                    raise ValueError(f"rendered {page_count(pdf)} pages, expected 1")
                return Rendered(pdf, markup, tuple(dropped), scale, measured)
            finally:
                browser.close()
    return _run_on_own_thread(work, timeout)
