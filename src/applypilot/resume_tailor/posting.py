# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""A job posting's text, split into weighted segments a résumé can be scored against.

Greenhouse, Lever and Ashby postings are read from each board's public JSON
API; any other URL falls back to the page's HTML. A posting the board no longer
lists, or a page that redirects elsewhere (a closed job sent to the careers
home), raises ``PostingUnavailable`` rather than yielding someone else's text.
Requirements count most, the role's duties next, and the company pitch,
benefits and legal notices least.
"""
from __future__ import annotations

import html as html_lib
import json
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

_UA = "ApplyPilot/0.3 resume-tailor"  # ASCII only: some boards refuse a non-ASCII User-Agent


class PostingUnavailable(ValueError):
    """The posting is closed, moved, or not on its board any more."""


@dataclass(frozen=True)
class Segment:
    text: str
    weight: float
    heading: str = ""


@dataclass(frozen=True)
class Posting:
    title: str
    text: str
    url: str = ""
    company: str = ""
    segments: tuple[Segment, ...] = field(default=())


# Heading → weight. The first matching pattern wins.
_HEADINGS = (
    (re.compile(r"\b(nice|bonus|plus|preferred|desired|ideal(ly)?)\b", re.I), 0.7),
    (re.compile(r"\b(benefit|perks|compensation|salary|pay|equal|eeo|accommodat|privacy|about us|who we are|"
                r"our (mission|culture|values|story)|life at|why join|location|hybrid|pto|notice|referral|"
                r"instructions|scam|united states|canada|united kingdom|insurance|wellness|(what )?we offer)\b",
                re.I), 0.1),
    (re.compile(r"\b(qualif|requir|must|you have|you bring|you('|’)?ll bring|we('|’)?re looking|looking for|"
                r"about you|who you are|skills|experience|what you('|’)?ll need|what you need|need to bring|"
                r"should have|basic|minimum|competenc)", re.I), 1.0),
    (re.compile(r"\b(responsib|what you('|’)?ll do|you will|the role|role|duties|day[- ]to[- ]day|in this role|"
                r"your impact|projects|what you('|’)?ll work|what you('|’)?ll achieve)", re.I), 0.85),
)
_BOILERPLATE = re.compile(
    r"equal (employment )?opportunit|without regard to|accommodation|e-?verify|privacy (policy|notice)|"
    r"\b401\(?k\)?|insurance|paid time off|parental leave|salary range|pay range|base pay|"
    r"compensation (range|package)|\$\d{2,3}[,.]?\d{0,3}\s*(-|–|—|to)\s*\$|benefits|visa sponsorship is not|"
    r"walks of life|encourage(d)? you to apply|meet (all|every|100%)|that[’']?s okay|background check|"
    r"medical|dental|stipend|\bpto\b|wellness|perks|retirement|pension|fertility|relocation expense|snacks|"
    r"\bequity\b|ad&d|disability coverage|commuter|employee assistance|by clicking|recruiting scam|"
    r"fair chance|criminal histor|consider for employment",
    re.I,
)


def html_to_text(markup: str) -> str:
    """Visible text with one line per block element, so list items stay separate."""
    markup = html_lib.unescape(markup) if "&lt;" in markup else markup
    markup = re.sub(r"(?is)<(script|style|noscript|svg|head)\b.*?</\1>", " ", markup)
    markup = re.sub(r"(?i)<br\s*/?>", "\n", markup)
    markup = re.sub(r"(?i)</?(p|div|li|ul|ol|h[1-6]|tr|section|article|header|footer)\b[^>]*>", "\n", markup)
    text = html_lib.unescape(re.sub(r"<[^>]+>", " ", markup))
    lines = [re.sub(r"[ \t ]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(line for line in lines if line)


def _sentences(line: str) -> list[str]:
    if len(line) <= 220:
        return [line]
    return [part.strip() for part in re.split(r"(?<=[.;!?])\s+(?=[A-Z])", line) if part.strip()]


def segments(text: str, title: str = "") -> tuple[Segment, ...]:
    """Split posting text into scored units, weighted by the heading they sit under."""
    out: list[Segment] = []
    if title.strip():
        out.append(Segment(title.strip(), 1.0, "title"))
    heading, weight = "", 0.5
    for raw in text.split("\n"):
        line = re.sub(r"^\s*[•●▪◦‣∙·\-–*]\s*", "", raw).strip()
        if not line:
            continue
        words = line.split()
        letters = re.sub(r"[^A-Za-z]", "", line)
        named = any(pattern.search(line) for pattern, _ in _HEADINGS)
        strong = line.endswith(":") or (letters.isupper() and len(letters) > 2)
        capitalized = sum(word[:1].isupper() for word in words) / len(words)
        # Inside a requirements or duties list, a short capitalized line ("Proficiency in
        # JavaScript and React") is an item, unless it names a new section.
        weak = (capitalized >= 0.6 or line.endswith("?")) and (weight < 0.85 or named)
        is_heading = (len(line) <= 70 and not line.endswith(".") and len(words) <= 9
                      and (strong or weak or (named and len(words) <= 5)))
        if is_heading:
            heading = line.rstrip(":")
            weight = next((w for pattern, w in _HEADINGS if pattern.search(heading)), 0.5)
            continue
        for sentence in _sentences(line):
            if len(sentence) < 12:
                continue
            w = 0.05 if _BOILERPLATE.search(sentence) else weight
            out.append(Segment(sentence, w, heading))
    return tuple(out)


def make_posting(text: str, *, title: str = "", url: str = "", company: str = "") -> Posting:
    if "<" in text and re.search(r"(?i)</(p|li|div|ul)>", text):
        text = html_to_text(text)
    return Posting(title=title, text=text, url=url, company=company, segments=segments(text, title))


def _open(url: str, *, timeout: float, accept: str) -> tuple[bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": _UA, "Accept": accept})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read(4_000_000), response.geturl()


def _get(url: str, *, timeout: float, accept: str = "application/json") -> bytes:
    return _open(url, timeout=timeout, accept=accept)[0]


def _greenhouse(url: str, timeout: float) -> Posting | None:
    parts = urlsplit(url)
    host, path = parts.netloc.casefold(), parts.path
    match = re.search(r"/([^/]+)/jobs/(\d+)", path) if "greenhouse.io" in host else None
    job_id = match.group(2) if match else (parse_qs(parts.query).get("gh_jid") or [""])[0]
    board = match.group(1) if match else (parse_qs(parts.query).get("for") or [""])[0]
    if not (job_id and board):
        return None
    data = json.loads(_get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs/{job_id}", timeout=timeout))
    return make_posting(html_to_text(str(data.get("content") or "")), title=str(data.get("title") or ""),
                        url=url, company=str(data.get("company_name") or board))


def _lever(url: str, timeout: float) -> Posting | None:
    match = re.search(r"jobs\.(?:eu\.)?lever\.co/([^/]+)/([0-9a-f-]{36})", url)
    if not match:
        return None
    api = "api.eu.lever.co" if ".eu.lever.co" in url else "api.lever.co"
    data = json.loads(_get(f"https://{api}/v0/postings/{match.group(1)}/{match.group(2)}", timeout=timeout))
    blocks = [str(data.get("descriptionPlain") or html_to_text(str(data.get("description") or "")))]
    for item in data.get("lists") or []:
        blocks.append(str(item.get("text") or "").strip() + ":")
        blocks.append(html_to_text(str(item.get("content") or "")))
    blocks.append(str(data.get("additionalPlain") or ""))
    return make_posting("\n".join(blocks), title=str(data.get("text") or ""), url=url, company=match.group(1))


def _ashby(url: str, timeout: float) -> Posting | None:
    match = re.search(r"jobs\.ashbyhq\.com/([^/?#]+)/([0-9a-f-]{36})", url)
    if not match:
        return None
    board = json.loads(_get(f"https://api.ashbyhq.com/posting-api/job-board/{match.group(1)}", timeout=timeout))
    for job in board.get("jobs") or []:
        if str(job.get("id")) == match.group(2) or match.group(2) in str(job.get("jobUrl") or ""):
            text = str(job.get("descriptionPlain") or html_to_text(str(job.get("descriptionHtml") or "")))
            return make_posting(text, title=str(job.get("title") or ""), url=url, company=match.group(1))
    raise PostingUnavailable(f"{match.group(1)}'s Ashby board no longer lists this posting")


def fetch_posting(url: str, *, timeout: float = 15.0) -> Posting:
    """Read a public posting. Raises when nothing usable comes back."""
    for reader in (_greenhouse, _lever, _ashby):
        try:
            posting = reader(url, timeout)
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 410):
                raise PostingUnavailable(f"the board no longer lists this posting (HTTP {exc.code})") from exc
            posting = None
        except PostingUnavailable:
            raise
        except Exception:
            posting = None
        if posting is not None and len(posting.text) >= 200:
            return posting
    raw, final_url = _open(url, timeout=timeout, accept="text/html")
    if urlsplit(final_url).path.rstrip("/") != urlsplit(url).path.rstrip("/"):
        raise PostingUnavailable(f"the posting page now redirects to {final_url}")
    page = raw.decode("utf-8", "replace")
    title_match = re.search(r"(?is)<title>(.*?)</title>", page)
    for blob in re.findall(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', page):
        try:
            data = json.loads(blob)
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if isinstance(item, dict) and item.get("@type") == "JobPosting" and item.get("description"):
                return make_posting(html_to_text(str(item["description"])), title=str(item.get("title") or ""), url=url)
    text = html_to_text(page)
    if len(text) < 200:
        raise ValueError("the posting page had too little text to tailor against")
    return make_posting(text, title=html_lib.unescape(title_match.group(1)).strip() if title_match else "", url=url)


def read_posting(value: str, *, title: str = "", timeout: float = 15.0) -> Posting:
    """A URL, a path to a .txt/.html/.json file, or the posting text itself."""
    if re.match(r"https?://", value.strip()):
        posting = fetch_posting(value.strip(), timeout=timeout)
        if title:
            posting = make_posting(posting.text, title=title, url=posting.url, company=posting.company)
        return posting
    path = Path(value).expanduser()
    if len(value) < 4096 and "\n" not in value and path.is_file():
        raw = path.read_text(encoding="utf-8")
        if path.suffix.lower() == ".json":
            data = json.loads(raw)
            return make_posting(str(data.get("description") or data.get("text") or ""),
                                title=title or str(data.get("title") or ""), url=str(data.get("url") or ""),
                                company=str(data.get("company") or ""))
        return make_posting(raw, title=title)
    return make_posting(value, title=title)
