# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests for rules_keyer_v2.py: every version 1 test, run against version 2, plus the version 2 changes.

Expected values come from KEYING_RULES.md v4, addendum v4a and the profile.

    python -m unittest benchmarks/public_postings/keyer/test_rules_keyer_v2.py
"""
from __future__ import annotations

import ast
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules_keyer_v2  # noqa: E402
import test_rules_keyer as base  # noqa: E402

base.rk = rules_keyer_v2
base.PROFILE = rules_keyer_v2.Profile.load(rules_keyer_v2.DEFAULT_PROFILE)
from test_rules_keyer import (DRAFTED, Categories, Flags, ProfileFacts, RowShape, answer, control, key,  # noqa: E402,F401
                              one, radios)


class IndependenceV2(unittest.TestCase):
    def test_imports_only_the_standard_library(self):
        tree = ast.parse((HERE / "rules_keyer_v2.py").read_text())
        modules = {(n.module or "").split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
        modules |= {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
        self.assertLessEqual(modules, {"__future__", "argparse", "json", "re", "sys", "collections", "dataclasses",
                                       "pathlib", "typing"})


class Version2(unittest.TestCase):
    def test_long_or_compound_section_3_question_is_flagged(self):
        long = ("Do you have the permanent, legal right to work in the U.S.? (We are only able to evaluate citizens and "
                "permanent residents. We do not offer visa sponsorship.)")
        _, flags = key(control(long, "select-one", True, options=["Yes", "No"]))
        self.assertTrue(flags)
        _, flags = key(control("Are you pursuing a bachelor's degree? And will you continue after the summer?",
                               "select-one", True, options=["Yes", "No"]))
        self.assertTrue(flags)

    def test_permanent_right_to_work_is_not_sponsorship(self):
        self.assertEqual(one(control("Do you have a permanent legal right to work in the US?", "select-one", True,
                                     options=["Yes", "No"])), answer("Yes"))

    def test_completion_date_is_graduation_not_degree(self):
        self.assertEqual(one(control("When do you expect to complete your degree? (MM/YYYY)", required=True)),
                         answer("05/2027"))

    def test_relocation_plan_is_applicant_only(self):
        self.assertEqual(one(control("What is your plan for relocation?", "textarea", True)), DRAFTED)

    def test_commuting_distance_is_flagged(self):
        _, flags = key(control("Are you within commuting distance of our Boise office?", "select-one", True,
                               options=["Yes", "No"]))
        self.assertTrue(flags)

    def test_yes_option_claiming_residence_is_flagged(self):
        _, flags = key(*radios("Are you able to work from our office 3 days per week?",
                               ["Yes, I'm based in this location", "No, but I'm willing to relocate"]))
        self.assertTrue(flags)

    def test_sharing_resume_with_other_teams_is_an_opt_in(self):
        row = one(*radios("May we share your resume with recruiting teams in other locations?", ["Yes", "No"]))
        self.assertEqual(row["members"], {"yes": "unselected", "no": "selected"})

    def test_na_is_not_no(self):
        self.assertFalse(rules_keyer_v2.no_like("N/A"))
        self.assertTrue(rules_keyer_v2.no_like("No"))


if __name__ == "__main__":
    unittest.main()
