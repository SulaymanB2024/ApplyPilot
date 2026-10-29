# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""The documented answer-key rule touches only the rows it selects."""
from __future__ import annotations

import pytest

from benchmarks.public_postings import key_rules

KEY = """from typing import Any
EXPECTATIONS: dict[tuple[str, str], dict[str, Any]] = {('t-1', 'phone'): {'answer': '+14155550139',
                          'by_label': {'country': {'answer': 'United States', 'category': 'expected'}},
                          'category': 'expected'},
 ('t-1', 'country'): {'answer': 'United States', 'category': 'expected'},
 ('t-2', 'phone'): {'by_label': {'country': {'answer_prefix': 'United States', 'category': 'expected'}},
                    'category': 'expected'}}
"""
CAPTURES = {"postings": [
    {"benchmark_id": "t-1", "controls": [
        {"control_type": "custom-dropdown", "control_id": "country", "label": "Country *", "section_heading": "Phone"},
        {"control_type": "custom-dropdown", "control_id": "residence", "label": "Country", "section_heading": ""}]},
    {"benchmark_id": "t-2", "controls": [
        {"control_type": "custom-dropdown", "control_id": "country", "label": "Country*", "section_heading": "Phone"}]},
    {"benchmark_id": "t-3", "controls": [
        {"control_type": "text", "control_id": "country", "label": "Country", "section_heading": "Phone"}]}]}


def test_the_dialing_country_rule_rewrites_only_selected_rows() -> None:
    rows = key_rules.dialing_country_rows(CAPTURES)
    assert rows == [("t-1", "phone", "country"), ("t-2", "phone", "country")]  # not residence, not a text box
    text, report = key_rules.apply_dialing_country(KEY, rows, "United States +1")
    after = key_rules._load(text)
    assert after[("t-1", "phone")]["by_label"]["country"] == {"answer": "United States +1", "category": "expected"}
    assert after[("t-2", "phone")]["by_label"]["country"] == {"answer": "United States +1", "category": "expected"}
    assert after[("t-1", "country")] == {"answer": "United States", "category": "expected"}  # residence untouched
    assert len(report["changed"]) == 2
    again, report = key_rules.apply_dialing_country(text, rows, "United States +1")
    assert again == text and len(report["already"]) == 2


def test_the_rule_answer_comes_from_the_profile_and_its_calling_code() -> None:
    assert key_rules.dialing_country_answer({"contact": {"country": "United States", "phone": "+14155550139"}}) == \
        "United States +1"
    with pytest.raises(ValueError):
        key_rules.dialing_country_answer({"contact": {"country": "United States", "phone": "+447700900123"}})
