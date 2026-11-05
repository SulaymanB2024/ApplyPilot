# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Read the posting's own location from the page.

Questions such as "Are you authorized to work in the country for which you
are applying?" can only be answered when the job's country is known. Most ATS
pages publish it as schema.org ``JobPosting`` JSON-LD; Lever's application page
also shows it in the posting header. Reading either is passive. A posting that
spans several countries yields no location, so those questions stay in review.
"""
from __future__ import annotations

import json
import re
from typing import Any, Iterable

_COUNTRY_NAMES = {
    "US": "United States", "USA": "United States", "UNITED STATES": "United States",
    "UNITED STATES OF AMERICA": "United States",
    "GB": "United Kingdom", "UK": "United Kingdom", "UNITED KINGDOM": "United Kingdom",
    "CA": "Canada", "CANADA": "Canada", "AU": "Australia", "AUSTRALIA": "Australia",
    "DE": "Germany", "GERMANY": "Germany", "IN": "India", "INDIA": "India",
    "SG": "Singapore", "SINGAPORE": "Singapore", "IE": "Ireland", "IRELAND": "Ireland",
    "FRANCE": "France", "NETHERLANDS": "Netherlands", "JAPAN": "Japan", "SWITZERLAND": "Switzerland",
    "SPAIN": "Spain", "MEXICO": "Mexico", "BRAZIL": "Brazil", "ISRAEL": "Israel",
}
_US_STATES = frozenset(
    "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY "
    "NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
)

# Lever's posting header on the application page. Other ATSs rely on JSON-LD.
_HEADER_SELECTORS = ".posting-categories .location, .posting-category.location"

_READ_SCRIPT = r"""
(selectors) => ({
  jsonld: Array.from(document.querySelectorAll('script[type="application/ld+json"]')).map(s => s.textContent || ''),
  header: Array.from(document.querySelectorAll(selectors))
    .map(el => (el.innerText || el.textContent || '').trim()).filter(Boolean),
  // A page-level "Location: City, Country" line, outside the form and its labels.
  labelled: Array.from(document.querySelectorAll('p, li, dd, span, div'))
    .filter(el => !el.closest('form, label') && el.children.length === 0)
    .map(el => (el.innerText || el.textContent || '').trim())
    .map(text => (text.match(/^Location\s*:\s*(.+)$/i) || [])[1]).filter(Boolean).slice(0, 5),
})
"""


def _country_name(value: Any) -> str | None:
    if isinstance(value, dict):
        value = value.get("name") or value.get("addressCountry")
    if not isinstance(value, str) or not value.strip():
        return None
    return _COUNTRY_NAMES.get(value.strip().upper(), value.strip())


def _items(value: Any) -> list[Any]:
    return value if isinstance(value, list) else [value] if value else []


def _postings(block: Any) -> Iterable[dict[str, Any]]:
    for item in _items(block):
        if not isinstance(item, dict):
            continue
        yield from _postings(item.get("@graph"))
        kinds = _items(item.get("@type"))
        if "JobPosting" in kinds:
            yield item


def location_from_jsonld(blocks: Iterable[str]) -> str | None:
    """Return "<locality>, <region>, <country>" for a single-country posting."""
    places: list[tuple[str, str, str]] = []
    for text in blocks:
        try:
            data = json.loads(text)
        except (TypeError, ValueError):
            continue
        for posting in _postings(data):
            for location in _items(posting.get("jobLocation")):
                address = location.get("address") if isinstance(location, dict) else None
                if isinstance(address, dict):
                    country = _country_name(address.get("addressCountry"))
                    if country:
                        places.append((str(address.get("addressLocality") or ""), str(address.get("addressRegion") or ""), country))
            for requirement in _items(posting.get("applicantLocationRequirements")):
                country = _country_name(requirement)
                if country:
                    places.append(("", "", country))
    countries = {country for _, _, country in places}
    if len(countries) != 1:
        return None
    locality, region, country = next(place for place in places if place[2] in countries)
    return ", ".join(part for part in (locality, region, country) if part)


def location_from_text(text: str) -> str | None:
    """Resolve a header such as "New York, NY" to a single-country location."""
    parts = [part.strip() for part in re.split(r"[;/|]|\s+or\s+", text) if part.strip()]
    countries = set()
    for part in parts:
        state = re.search(r",\s*([A-Z]{2})\s*$", part)
        if (state and state.group(1) in _US_STATES) or re.search(r"\bWashington,?\s*D\.?C\.?$", part):
            countries.add("United States")
            continue
        named = [name for key, name in _COUNTRY_NAMES.items()
                 if re.search(r"(?:^|[\s,(-])" + re.escape(key) + r"(?:$|[\s,)-])", part.upper())]
        if len(set(named)) != 1:
            return None
        countries.add(named[0])
    if len(countries) != 1:
        return None
    country = countries.pop()
    return text if country.casefold() in text.casefold() else f"{text}, {country}"


def page_job_location(page: Any) -> str | None:
    """Read the posting location from the current page, or None when unclear."""
    try:
        found = page.main_frame.evaluate(_READ_SCRIPT, _HEADER_SELECTORS)
    except Exception:
        return None
    location = location_from_jsonld(found.get("jsonld") or [])
    if location:
        return location
    headers = sorted(set(found.get("header") or []))
    if headers:
        return location_from_text(headers[0]) if len(headers) == 1 else None
    labelled = sorted(set(found.get("labelled") or []))
    return location_from_text(labelled[0]) if len(labelled) == 1 else None
