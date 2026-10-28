# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Validate the local public-listing.v2 wire boundary before importing its facts.

This implements the inspected producer contract, not a claim about a deployed
public feed. Application destinations occur only in the user-selected archive.
"""
from __future__ import annotations

import math
import re
from datetime import date, timedelta
from uuid import UUID

from applypilot.aggregation.timing import Deadline, instant


def strict(value, keys, optional=()):
    if not isinstance(value, dict) or set(value) - set(keys) - set(optional) or set(keys) - set(value):
        raise ValueError("invalid/unsupported native contract fields")


def text(value, *, nullable=False, limit=4096):
    if nullable and value is None:
        return
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("invalid native text")


def strings(value, maximum, *, pattern=None, choices=None):
    if not isinstance(value, list) or len(value) > maximum:
        raise ValueError("invalid native list")
    for item in value:
        text(item)
        if (pattern and not re.fullmatch(pattern, item)) or (choices and item not in choices):
            raise ValueError("invalid native list item")


def enum(value, choices):
    if value not in choices:
        raise ValueError("invalid native enum")


def validate_listing(listing, public_url):
    keys = "schemaVersion id slug employer title summary description locations countryCodes usEligibility categories industry term workplaceType compensation eligibility deadline postedOn firstSeenAt verifiedAt freshUntil status closedAt applicationAvailable attribution history".split()
    strict(listing, keys, ("idAliases", "payStatus", "jobFamilies"))
    if listing["schemaVersion"] != "public-listing.v2":
        raise ValueError("unsupported public listing schema")
    UUID(listing["id"])
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", listing["slug"]) or len(listing["slug"]) > 220:
        raise ValueError("invalid native slug")
    employer = listing["employer"]
    strict(employer, ("id", "name", "slug", "domain"))
    UUID(employer["id"])
    text(employer["name"])
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", employer["slug"]):
        raise ValueError("invalid native employer slug")
    if employer["domain"] is not None and not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}", employer["domain"]):
        raise ValueError("invalid native employer domain")
    text(listing["title"])
    for key, limit in (("summary", 5000), ("description", 60000), ("industry", 4096), ("term", 4096)):
        if listing[key] != "":
            text(listing[key], nullable=True, limit=limit)
    for key, limit in (("locations", 100), ("categories", 30), ("countryCodes", 100)):
        strings(listing[key], limit, pattern=r"[A-Z]{2}" if key == "countryCodes" else None)
    enum(listing["usEligibility"], {"US_LOCATION", "US_REMOTE"})
    enum(listing["workplaceType"], {"ONSITE", "HYBRID", "REMOTE", "UNKNOWN"})
    if (listing["usEligibility"] == "US_LOCATION" and "US" not in listing["countryCodes"]) or (listing["usEligibility"] == "US_REMOTE" and listing["workplaceType"] != "REMOTE"):
        raise ValueError("native US eligibility lacks location evidence")
    eligibility = listing["eligibility"]
    strict(eligibility, "degrees majors graduationYears sponsorship notes".split(), ("citizenship", "securityClearance"))
    strings(eligibility["degrees"], 20)
    strings(eligibility["majors"], 100)
    strings(eligibility["graduationYears"], 20, pattern=r"20\d{2}")
    enum(eligibility["sponsorship"], {"YES", "NO", "UNKNOWN"})
    if eligibility["notes"] != "":
        text(eligibility["notes"], nullable=True, limit=5000)
    if "citizenship" in eligibility:
        enum(eligibility["citizenship"], {"US_REQUIRED", "NOT_REQUIRED", "UNKNOWN"})
    if "securityClearance" in eligibility:
        enum(eligibility["securityClearance"], {"REQUIRED", "ELIGIBLE", "NOT_REQUIRED", "UNKNOWN"})
    if "payStatus" in listing:
        enum(listing["payStatus"], {"PAID", "UNPAID", "UNKNOWN"})
    if "jobFamilies" in listing:
        strings(listing["jobFamilies"], 9, choices={"SOFTWARE_ENGINEERING", "PRODUCT_MANAGEMENT", "DESIGN", "DATA", "FINANCE", "MARKETING", "BUSINESS_OPERATIONS", "ENGINEERING", "OTHER"})
        if len(set(listing["jobFamilies"])) != len(listing["jobFamilies"]):
            raise ValueError("duplicate native job family")
    compensation = listing["compensation"]
    if compensation is not None:
        strict(compensation, ("min", "max", "currency", "unit"))
        numbers = [compensation[k] for k in ("min", "max") if compensation[k] is not None]
        if not numbers or any(isinstance(n, bool) or not isinstance(n, (int, float)) or not math.isfinite(n) or n < 0 for n in numbers):
            raise ValueError("invalid native compensation interval")
        if len(numbers) == 2 and numbers[0] > numbers[1]:
            raise ValueError("reversed native compensation interval")
        if not re.fullmatch(r"[A-Z]{3}", compensation["currency"]):
            raise ValueError("invalid native currency")
        enum(compensation["unit"], {"HOUR", "WEEK", "MONTH", "YEAR", "TOTAL", "UNKNOWN"})
        if listing.get("payStatus") == "UNPAID":
            raise ValueError("unpaid native role cannot invent compensation")
    deadline = listing["deadline"]
    if not isinstance(deadline, dict):
        raise ValueError("invalid native deadline")
    kind = deadline.get("kind")
    enum(kind, {"DATE", "INSTANT", "ROLLING", "UNKNOWN"})
    strict(deadline, {"DATE": ("kind", "date", "timeZone"), "INSTANT": ("kind", "at", "timeZone")}.get(kind, ("kind",)))
    if kind == "INSTANT" and not deadline.get("timeZone"):
        raise ValueError("native instant requires a named timezone")
    parsed = Deadline.from_metadata({"deadline_kind": kind, "deadline_value": deadline.get("at") or deadline.get("date") or "",
                                     "deadline_timezone": deadline.get("timeZone") or "", "deadline_certainty": "confirmed"})
    verified = instant(listing["verifiedAt"])
    if not instant(listing["firstSeenAt"]) <= verified < instant(listing["freshUntil"]) <= verified + timedelta(days=1):
        raise ValueError("invalid native verification chronology")
    if listing["postedOn"] is not None:
        date.fromisoformat(listing["postedOn"])
    enum(listing["status"], {"ACTIVE", "CLOSED", "WITHDRAWN"})
    if not isinstance(listing["applicationAvailable"], bool):
        raise ValueError("invalid native application availability")
    if listing["closedAt"] is not None:
        instant(listing["closedAt"])
    if listing["status"] == "ACTIVE" and listing["closedAt"] is not None:
        raise ValueError("active native role has a closure timestamp")
    if not isinstance(listing["attribution"], list) or len(listing["attribution"]) > 20:
        raise ValueError("invalid native attribution")
    for source in listing["attribution"]:
        strict(source, ("name", "url"))
        text(source["name"])
        public_url(source["url"])
    if not isinstance(listing["history"], list) or len(listing["history"]) > 100:
        raise ValueError("invalid native history")
    for change in listing["history"]:
        strict(change, ("id", "at", "kind", "summary"))
        text(change["id"])
        text(change["summary"])
        instant(change["at"])
        enum(change["kind"], {"OPENED", "CLOSED", "REOPENED", "DEADLINE_CHANGED"})
    return parsed
