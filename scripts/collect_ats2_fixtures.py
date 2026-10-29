#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-only
"""Project six retained public captures per ATS into independently usable fixtures.

This does not visit later pages or supply applicant data. Optional public GETs
retain only metadata and response hashes, never session configuration/tokens.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
from html import unescape
import json
from pathlib import Path
import re
import urllib.error
import urllib.request
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "benchmarks/public_postings/captures.json"
MAPPINGS = {
    "first name": "contact.first_name",
    "last name": "contact.last_name",
    "email": "contact.email",
    "confirm your email": "contact.email",
    "phone number": "contact.phone",
    "linkedin": "links.linkedin",
    "website": "links.website",
    "facebook": "links.facebook",
    "x (fka twitter)": "links.x",
}


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--http", action="store_true", help="GET public URLs serially; no browser or form actions")
    args = parser.parse_args()
    data = json.loads(SOURCE.read_text())
    # A provider 403 is recorded once and stops further requests to that ATS.
    denied: dict[str, dict] = {}
    for record in data["postings"]:
        ats = record["ats"]
        if ats not in {"workday", "smartrecruiters"}:
            continue
        target = ROOT / "tests/fixtures" / ats / (record["benchmark_id"] + ".json")
        target.parent.mkdir(parents=True, exist_ok=True)
        fields = []
        for original in record["fields"]:
            field = dict(original)
            field["options"] = data["option_sets"][field.pop("options_ref")]
            key = field["label"].strip(" *:").casefold()
            path = MAPPINGS.get(key)
            field["inventory"] = {
                "profile_path": path,
                "policy": "confirmed_profile"
                if path
                else "explicit_upload_permission"
                if field["control_type"] == "file"
                else "observed_option_required"
                if field["control_type"] == "custom-dropdown"
                else "reviewed_answer_required",
            }
            fields.append(field)
        value = {
            "schema_version": 1,
            "kind": "public_dom_metadata",
            "ats": ats,
            "benchmark_id": record["benchmark_id"],
            "employer": record["employer"],
            "title": record["title"],
            "url": record["url"],
            "posting_url": record["posting_url"],
            "retrieved_utc": record["retrieved_utc"],
            "stage": record["stage"],
            "gate": record["gate"],
            "markers": record["markers"],
            "fields": fields,
            "source": {
                "path": str(SOURCE.relative_to(ROOT)),
                "sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                "record_sha256": digest(record),
                "method": record["method"],
            },
            "later_pages": {
                "observed": False,
                "boundary": "Account gate" if ats == "workday" else "Requires applicant information; not advanced",
                "test_fixture": "multipage.synthetic.html",
            },
        }
        if ats == "workday" and record["gate"] == "account_required":
            tenant = (urlsplit(record["url"]).hostname or "").split(".")[0]
            value["plan_gate"] = {
                "code": "account_required",
                "tenant": tenant,
                "message": f"account required at {tenant}",
            }
        if args.http:
            if ats in denied:
                value["http_recheck"] = {"state": "not_retried_after_provider_denial", **denied[ats]}
            else:
                checked = datetime.now(timezone.utc).isoformat()
                try:
                    request = urllib.request.Request(
                        record["url"], headers={"User-Agent": "ApplyPilot-public-fixture/0.3 (read-only)"}
                    )
                    with urllib.request.urlopen(request, timeout=12) as response:
                        raw = response.read(2 * 1024 * 1024)
                        html = raw.decode("utf-8", errors="replace")
                        title = re.search(r'<meta name="title" property="og:title" content="([^"]*)"', html)
                        value["http_recheck"] = {
                            "state": "public_shell_only",
                            "checked_utc": checked,
                            "status": response.status,
                            "response_sha256": hashlib.sha256(raw).hexdigest(),
                            "bytes": len(raw),
                            "job_title": unescape(title[1]) if title else None,
                            "note": "No rendered DOM or hidden application fields claimed; session configuration discarded",
                        }
                except (urllib.error.URLError, TimeoutError) as exc:
                    result = {"checked_utc": checked, "status": getattr(exc, "code", None), "error": type(exc).__name__}
                    value["http_recheck"] = {"state": "failed", **result}
                    if result["status"] in {401, 403, 429}:
                        denied[ats] = result
        elif target.exists():
            previous = json.loads(target.read_text())
            if "http_recheck" in previous:
                value["http_recheck"] = previous["http_recheck"]
        target.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")
        print(f"{ats} {record['benchmark_id']}: {len(fields)} observed controls; gate={record['gate']}", flush=True)


if __name__ == "__main__":
    main()
