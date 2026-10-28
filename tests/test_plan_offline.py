# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Offline regression coverage for captured public-posting plans."""
from benchmarks.public_postings.plan_offline import measure


def test_offline_replay_plans_fixed_captured_questions() -> None:
    result = measure(("public-04", "public-07", "public-13", "public-17"))
    gaps = {(row["posting"], row["question"]) for row in result["gaps"]}

    fixed = {
        ("public-04", "please select the country or countries you anticipate working in for the role in which you are applying."),
        ("public-07", "will you now or in the future require sponsorship for employment visa status (e.g., h-1b, etc.)?"),
        ("public-13", "how did you hear about openai?"),
        ("public-17", "do you, now or in the future, require sponorship to work in the country you currently reside in?"),
    }
    assert gaps.isdisjoint(fixed)
