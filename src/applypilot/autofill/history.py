# SPDX-License-Identifier: AGPL-3.0-only
"""Map explicitly observed repeated rows to confirmed profile records."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Any


@dataclass(frozen=True)
class HistoryAnswer:
    slot: str
    value: Any
    source: str


def history_answer(field: Any, profile: Any) -> HistoryAnswer | None:
    group, index = field.history_group, field.history_index
    if group not in {"education", "experience"} or type(index) is not int:
        return None
    records = getattr(profile, group)
    if not 0 <= index < len(records):
        return None
    label = " ".join(field.label.casefold().strip(" *:").split())
    # These ask about a completed credential, not this record's institution.
    if re.search(r"graduated from|completed (?:your |a )?degree|alma mater", label):
        return None
    mapping = ({
        r"(?:school|institution|university|college)(?: name)?": "institution",
        r"degree(?: type)?": "degree", r"(?:major|field of study|discipline)": "field_of_study",
        r"(?:currently (?:enrolled|attending|studying)|still (?:a )?student)": "current",
    } if group == "education" else {
        r"(?:company|employer|organization)(?: name)?": "organization",
        r"(?:job |position )?title|position": "title",
        r"(?:job |work )?location": "location",
        r"(?:currently (?:work|working|employed)(?: here)?|current job|i currently work here)": "current",
        r"(?:job |role |work )?(?:description|responsibilities|duties)": "bullets",
    })
    attribute = next((value for pattern, value in mapping.items() if re.fullmatch(pattern, label)), None)
    component = None
    matched = re.fullmatch(r"(start|end)(?: date)?(?: (month|year))?", label)
    if matched:
        attribute = matched.group(1) + "_date"
        component = matched.group(2)
        if component is None and field.options:
            offered = [str(value).strip() for value in field.options]
            if sum(bool(re.fullmatch(r"(?:19|20)\d\d", value)) for value in offered) > len(offered) / 2:
                component = "year"
            elif any(value.casefold() in {date(2000, month, 1).strftime("%B").casefold()
                                        for month in range(1, 13)} for value in offered):
                component = "month"
    if attribute is None:
        return None
    source = f"{group}.{index}.{attribute}"
    if any(source == path or source.startswith(path + ".") or path.startswith(source + ".")
           for raw in profile.review_required for path in (raw.removeprefix("profile."),)):
        return HistoryAnswer(source, None, source)
    value = getattr(records[index], attribute, None)
    if attribute == "bullets":
        value = "\n".join(bullet.source for bullet in value or [] if bullet.source.strip()) or None
    if component and isinstance(value, date):
        value = value.strftime("%B") if component == "month" else str(value.year)
    elif isinstance(value, date):
        value = value.isoformat()
    return HistoryAnswer(source, value, source)


def expand_history_rows(engine: Any, profile: Any) -> str | None:
    """Add only explicit history rows, with one safe button per observed group."""
    from applypilot.autofill.adapters import adapter_for_url

    if engine.settings.dry_run or not engine.settings.auto_continue:
        return None
    adapter = adapter_for_url(engine.page.url)
    if adapter is None:
        return None
    for group in ("education", "experience"):
        records = getattr(profile, group)
        if len(records) > 20:
            return "history_record_limit_requires_review"
        sections = adapter.repeated_sections(engine.page, group)
        count = sections.count()
        if not count or count >= len(records):
            continue
        for _ in range(len(records) - count):
            button = adapter.add_section(engine.page, group)
            if button.count() != 1 or not button.is_visible() or button.get_attribute("type") != "button":
                return "history_add_control_requires_review"
            before = sections.count()
            button.click()
            try:
                from playwright.sync_api import expect

                expect(sections).to_have_count(before + 1, timeout=engine.settings.render_timeout_ms)
            except Exception:  # noqa: BLE001 - native locator failures hold the row
                return "history_add_did_not_create_one_row"
    return None
