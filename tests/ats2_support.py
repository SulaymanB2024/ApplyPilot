# SPDX-License-Identifier: AGPL-3.0-only
"""Metadata-derived, offline replays; not retained raw vendor HTML."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"
PROFILE = {
    "contact": {
        "first_name": "Morgan",
        "last_name": "Example",
        "preferred_name": "Morgan",
        "email": "morgan@example.test",
        "phone": "+15125550123",
        "address_line": "100 Example Street",
        "city": "Austin",
        "region": "Texas",
        "postal_code": "78701",
        "country": "United States",
    },
    "links": [
        {"label": "linkedin", "url": "https://www.linkedin.com/in/example-fixture"},
        {"label": "website", "url": "https://example.test"},
    ],
    "education": [
        {
            "institution": "Example University",
            "degree": "BS",
            "field_of_study": "Computer Science",
            "end_date": "2024-05-01",
            "current": False,
        },
        {
            "institution": "Second University",
            "degree": "MS",
            "field_of_study": "Data Science",
            "end_date": "2026-05-01",
            "current": False,
        },
    ],
    "experience": [
        {
            "organization": "Example Labs",
            "title": "Engineer",
            "location": "Austin",
            "start_date": "2020-01-01",
            "end_date": "2022-12-01",
            "current": False,
        },
        {
            "organization": "Example Studio",
            "title": "Developer",
            "location": "Remote",
            "start_date": "2023-02-01",
            "end_date": "2025-08-01",
            "current": False,
        },
    ],
}


def public_fixtures(ats: str) -> list[dict]:
    return [json.loads(path.read_text()) for path in sorted((FIXTURES / ats).glob("public-*.json"))]


def public_replay(record: dict) -> str:
    """Preserve captured labels, types, IDs and open-shadow ID duplication.

    The recorded selectors establish host ancestry but are not raw DOM. This
    minimal replay intentionally adds no required choices or later-page facts.
    """
    if record["gate"]:
        return '<h1>Application</h1><h2>Sign In</h2><button type="button">Create Account</button>'
    controls = []
    for i, field in enumerate(record["fields"]):
        label, ident = escape(field["label"]), escape(field["control_id"] or f"fixture-{i}")
        kind = field["control_type"]
        attrs = f' id="{ident}" aria-label="{label}"' + (" required" if field["required"] else "")
        if field["name"]:
            attrs += f' name="{escape(field["name"])}"'
        if kind == "textarea":
            native = f"<textarea{attrs}></textarea>"
        elif kind == "custom-dropdown":
            native = f'<input{attrs} role="combobox" aria-autocomplete="list">'
        else:
            native = f'<input{attrs} type="{kind}">'
        ancestor = (
            "oc-apply-with-resume"
            if "oc-apply-with-resume" in field["selector"]
            else "oc-resume-upload"
            if "oc-resume-upload" in field["selector"]
            else "oc-avatar"
            if "oc-avatar" in field["selector"]
            else "div"
        )
        controls.append(
            {"id": field["control_id"] or f"host-{i}", "label": field["label"], "html": native, "ancestor": ancestor}
        )
    payload = json.dumps(controls).replace("</", "<\\/")
    return (
        """<!doctype html><meta charset="utf-8"><h1>Metadata-derived offline public replay</h1>
<form onsubmit="window.submissions++;event.preventDefault()"></form><script>
window.submissions=0;
for (const control of """
        + payload
        + """) {
 const ancestor=document.createElement(control.ancestor);document.querySelector('form').append(ancestor);
 const owner=document.createElement('spl-form-field');ancestor.append(owner);
 const label=document.createElement('label');label.textContent=control.label;owner.append(label);
 const host=document.createElement('spl-input');host.id=control.id;owner.append(host);
 host.attachShadow({mode:'open'}).innerHTML=control.html;
}
</script>"""
    )


def selector_readiness(record: dict, recipe) -> dict[str, str]:
    """Independent CSS selection on a metadata projection, with no DOM writes.

    BeautifulSoup/SoupSieve supplies CSS matching. This tests selector readiness,
    not browser hydration, selected-provider state or verified field filling.
    """
    from bs4 import BeautifulSoup
    from applypilot.autofill import FieldState
    from applypilot.autofill.adapters import adapter_for_url
    from applypilot.recipes.executor import _get

    markup = []
    for i, field in enumerate(record["fields"]):
        tag = "textarea" if field["control_type"] == "textarea" else "input"
        attrs = f' data-fixture-index="{i}" id="{escape(field["control_id"])}" name="{escape(field["name"])}" type="{escape(field["control_type"])}"'
        node = f"<{tag}{attrs}></{tag}>" if tag == "textarea" else f"<input{attrs}>"
        if "oc-resume-upload" in field["selector"]:
            node = f"<oc-resume-upload>{node}</oc-resume-upload>"
        markup.append(node)
    soup = BeautifulSoup("".join(markup), "html.parser")
    adapter = adapter_for_url(record["url"])
    result = {}
    for control in recipe.controls:
        value = _get(PROFILE, control.profile_path)
        if value is None or control.sensitive:
            continue
        matches = set()
        for selector in control.selectors:
            nodes = soup.select(selector.css)
            if len(nodes) != 1:
                continue
            index = int(nodes[0]["data-fixture-index"])
            field = record["fields"][index]
            state = FieldState.from_dict(field, frame_url=record["url"])
            if adapter.compatible(control.name, state):
                matches.add(index)
        if len(matches) == 1:
            field = record["fields"][matches.pop()]
            result[field["control_id"]] = str(value)
    return result
