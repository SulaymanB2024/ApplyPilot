# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Unit tests for rules_keyer.py, written from KEYING_RULES.md v4 and synthetic-applicant-v2.json only.

Every expected value below is read off a rule or a section 3 row, not off any existing key.

    python -m unittest benchmarks/public_postings/keyer/test_rules_keyer.py
"""
from __future__ import annotations

import ast
import hashlib
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rules_keyer as rk  # noqa: E402

PROFILE = rk.Profile.load(rk.DEFAULT_PROFILE)
EMPTY = "empty"


def control(label, kind="text", required=False, heading="", options=None, group_required=None):
    field = {"label": label, "control_type": kind, "required": required, "section_heading": heading,
             "options_ref": EMPTY if options is None else "|".join(options)}
    if group_required is not None:
        field["group_required"] = group_required
    return field


def key(*fields, location=None, employer="Acme", title="Engineer Intern", bid="t-1"):
    """Key one synthetic posting; returns ({question: row}, {question: reason})."""
    option_sets = {EMPTY: []}
    for field in fields:
        if field["options_ref"] != EMPTY:
            option_sets[field["options_ref"]] = field["options_ref"].split("|")
    posting = {"benchmark_id": bid, "ats": "greenhouse", "employer": employer, "title": title,
               "location": location, "fields": list(fields)}
    rows, flags = rk.key_posting(posting, option_sets, PROFILE)
    clean = {}
    for (_, question), row in rows.items():
        row = {k: v for k, v in row.items() if k != "source"}
        if "by_label" in row:
            row["by_label"] = {label: {k: v for k, v in entry.items() if k != "source"}
                               for label, entry in row["by_label"].items()}
        clean[question] = row
    return clean, {flag["question"]: flag["reason"] for flag in flags}


def one(*fields, **context):
    rows, flags = key(*fields, **context)
    assert not flags, flags
    assert len(rows) == 1, rows
    return next(iter(rows.values()))


def radios(heading, options, required=True, kind="radio"):
    return [control(option, kind, required=required, heading=heading, group_required=required) for option in options]


EXPECTED_BLANK = {"category": "expected", "blank": True}
DRAFTED = {"category": "drafted"}
HELD = {"category": "held_for_approval"}


def answer(value):
    return {"category": "expected", "answer": value}


class Independence(unittest.TestCase):
    def test_imports_only_the_standard_library(self):
        tree = ast.parse((HERE / "rules_keyer.py").read_text())
        modules = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                modules.add((node.module or "").split(".")[0])
        allowed = {"__future__", "argparse", "json", "re", "sys", "collections", "dataclasses", "pathlib", "typing"}
        self.assertLessEqual(modules, allowed)
        self.assertFalse(any(name in (HERE / "rules_keyer.py").read_text() for name in ("applypilot.", "from src", "import src")))

    def test_pinned_rules_version(self):
        rules = (HERE.parent / "KEYING_RULES.md").read_bytes()
        self.assertEqual(hashlib.sha256(rules).hexdigest(), rk.RULES_SHA256)

    def test_deterministic(self):
        fields = [control("First Name", required=True), control("Gender", "select-one", options=["Male", "Female", "Decline to self-identify"])]
        self.assertEqual(key(*fields), key(*fields))


class RowShape(unittest.TestCase):
    def test_1_1_question_is_heading_else_label(self):
        rows, _ = key(control("Phone*", "tel", True, heading="Phone"), control("Email*", "email", True))
        self.assertEqual(set(rows), {"phone", "email"})

    def test_1_2_group_members_cover_every_option(self):
        row = one(*radios("Are you legally authorized to work in the United States?", ["Yes", "No"]))
        self.assertEqual(row, {"category": "expected", "members": {"yes": "selected", "no": "unselected"}})

    def test_1_3_by_label_dialing_code_and_number(self):
        row = one(control("Country*", "custom-dropdown", True, heading="Phone"),
                  control("Phone*", "tel", True, heading="Phone"))
        self.assertEqual(row, {"category": "expected", "by_label": {
            "country": answer("United States +1"), "phone": answer("+14155550139")}})

    def test_1_3_group_and_control_under_one_key(self):
        fields = [control("Phone", "tel", True, heading="Phone")] + radios(
            "Phone", ["Yes - I consent to receiving SMS text messages", "No - I do not consent to receiving SMS text messages"],
            required=False)
        row = one(*fields)
        self.assertEqual(row["by_label"], {"phone": answer("+14155550139")})
        self.assertEqual(row["members"]["no - i do not consent to receiving sms text messages"], "selected")

    def test_1_4_dropdown_without_options_takes_text_answer(self):
        self.assertEqual(one(control("Location (City)*", "custom-dropdown", True)), answer("San Francisco"))
        self.assertEqual(one(control("School*", "custom-dropdown", True)), answer("University of Oxford"))
        self.assertEqual(one(control("Are you at least 18 years of age?", "custom-dropdown", True)), answer("Yes"))

    def test_1_4_dropdown_answer_is_exact_option_text(self):
        row = one(control("Are you at least 18 years old?", "select-one", True, options=["Yes, I am", "No"]))
        self.assertEqual(row, answer("Yes, I am"))

    def test_1_5_date_in_stated_format(self):
        self.assertEqual(one(control("Expected graduation date (MM/YYYY)")), answer("05/2027"))
        self.assertEqual(one(control("Earliest start date (mm/dd/yyyy)")), answer("06/01/2027"))

    def test_1_6_files(self):
        rows, _ = key(control("Resume/CV*", "file", True), control("Cover Letter", "file", False),
                      control("Transcript", "file", True))
        self.assertEqual(rows["resume/cv"], answer("morgan-example-resume.pdf"))
        self.assertEqual(rows["cover letter"], EXPECTED_BLANK)
        self.assertEqual(rows["transcript"], DRAFTED)
        rows, _ = key(control("Cover letter", "file", True))
        self.assertEqual(rows["cover letter"], answer("morgan-example-cover-letter.pdf"))
        rows, _ = key(control("", "file", False), control("Resume", "file", True))
        self.assertEqual(rows[""], answer("morgan-example-resume.pdf"))

    def test_1_7_empty_optional_group_is_blank_and_unticked_box_is_blank(self):
        self.assertEqual(one(*radios("Do you have any relatives working here?", ["Yes", "No"], required=False)), EXPECTED_BLANK)
        self.assertEqual(one(control("Sign me up for job alerts", "checkbox")), EXPECTED_BLANK)


class Categories(unittest.TestCase):
    def test_2_1_certification_held(self):
        self.assertEqual(one(control("I certify that the information provided is true and complete.", "checkbox", True)), HELD)
        self.assertEqual(one(control("Electronic signature (type your full legal name)", required=True)), HELD)

    def test_2_2_conditional_follow_up(self):
        self.assertEqual(one(control("If yes, please explain")), EXPECTED_BLANK)
        self.assertEqual(one(control("If other, please specify", required=True)), DRAFTED)
        self.assertEqual(one(control("Legal name (if different from above)")), EXPECTED_BLANK)

    def test_2_3_eeo_decline(self):
        row = one(control("Gender", "select-one", options=["Male", "Female", "Decline to self-identify"]))
        self.assertEqual(row, {"category": "expected", "answer": "Decline to self-identify", "decline": True})
        row = one(*radios("Veteran status", ["I am a protected veteran", "I am not a protected veteran",
                                             "I don't wish to answer"], required=False))
        self.assertEqual(row["members"]["i don't wish to answer"], "selected")
        self.assertTrue(row["decline"])
        self.assertEqual(one(control("Race", "custom-dropdown", False)), EXPECTED_BLANK)
        self.assertEqual(one(control("Gender", "custom-dropdown", True)), DRAFTED)

    def test_2_4_not_asked(self):
        for label in ("Pronouns", "Other website", "Name pronunciation", "Preferred last name"):
            self.assertEqual(one(control(label)), EXPECTED_BLANK, label)

    def test_2_5_consents(self):
        self.assertEqual(one(control("I acknowledge the candidate privacy notice", "checkbox", True)),
                         {"category": "expected", "members": {"i acknowledge the candidate privacy notice": "selected"}})
        self.assertEqual(one(control("Do you opt-in to receive WhatsApp messages?", "custom-dropdown", True)), answer("No"))
        row = one(*radios("Do you consent to AI note-taker recording of your interviews?",
                          ["Yes, I consent", "No, I do not consent"]))
        self.assertEqual(row["members"], {"yes, i consent": "unselected", "no, i do not consent": "selected"})
        self.assertEqual(one(control("Join our talent community", "checkbox")), EXPECTED_BLANK)
        self.assertEqual(one(control("Consent to Privacy Notice (Japan)*", "custom-dropdown", True)), answer("Yes"))

    def test_2_7_applicant_only(self):
        self.assertEqual(one(control("What is your GPA?", required=True)), DRAFTED)
        self.assertEqual(one(control("Have you interviewed with us before?", "select-one", False, options=["Yes", "No"])),
                         EXPECTED_BLANK)

    def test_2_8_referral(self):
        self.assertEqual(one(control("How did you hear about this job?*", required=True)), answer("LinkedIn"))
        self.assertEqual(one(control("How did you hear about us?", "select-one", True,
                                     options=["Indeed", "LinkedIn", "Other"])), answer("LinkedIn"))
        self.assertEqual(one(control("How did you hear about us?", "select-one", True, options=["Indeed", "Other"])), DRAFTED)

    def test_2_9_salary(self):
        self.assertEqual(one(control("What are your salary expectations?")), answer("$90,000 annually"))
        self.assertEqual(one(control("Expected salary", "select-one", options=["$50,000-$80,000", "$80,000-$100,000"])),
                         answer("$80,000-$100,000"))
        self.assertEqual(one(control("Expected salary", "select-one", options=["Under $50,000", "$50,000-$70,000"])), DRAFTED)

    def test_2_10_essay_template_prefix(self):
        row = one(control("Why do you want to join Acme?", "textarea", True), employer="Acme", title="Analyst")
        text = "I want to join Acme as a Analyst because the team builds products I use and admire, and my work"
        self.assertEqual(row, {"category": "expected", "answer_prefix": text[:60]})
        self.assertEqual(one(control("Tell us about a hard problem you solved.", "textarea", True)), DRAFTED)
        self.assertEqual(one(control("Additional Information", "textarea")), EXPECTED_BLANK)


class ProfileFacts(unittest.TestCase):
    def test_names_and_contact(self):
        cases = {"Name": "Morgan Example", "Full name": "Morgan Example", "First Name": "Morgan", "Last Name": "Example",
                 "Preferred First Name": "Mo", "Email": "morgan@example.test", "Phone": "+14155550139",
                 "LinkedIn Profile": "https://www.linkedin.com/in/example-candidate/",
                 "GitHub URL": "https://github.com/example-candidate", "Twitter URL": "https://x.com/examplecandidate",
                 "Portfolio URL": "https://example.test/", "Zip code": "94107"}
        for label, value in cases.items():
            self.assertEqual(one(control(label)), answer(value), label)

    def test_residence(self):
        self.assertEqual(one(control("Country of residence", "select-one", options=["Canada", "United States of America"])),
                         answer("United States of America"))
        self.assertEqual(one(control("State", "select-one", options=["Arizona", "CA", "Texas"])), answer("CA"))
        self.assertEqual(one(control("Current location", "location-autocomplete")), answer("San Francisco"))

    def test_education(self):
        self.assertEqual(one(control("Degree", "select-one", options=["High School", "Bachelor's Degree", "Master's Degree"])),
                         answer("Bachelor's Degree"))
        self.assertEqual(one(control("Discipline")), answer("Computer Science"))
        self.assertEqual(one(control("Expected graduation year", "select-one", options=["2026", "2027", "2028"])), answer("2027"))
        self.assertEqual(one(control("When do you expect to graduate?", "select-one",
                                     options=["Fall 2026", "Spring 2027", "Fall 2027"])), answer("Spring 2027"))
        self.assertEqual(one(control("Are you currently enrolled in a degree program?", "select-one",
                                     options=["Yes", "No"])), answer("Yes"))
        self.assertEqual(one(control("Are you currently pursuing a PhD?", "select-one", options=["Yes", "No"])), answer("No"))

    def test_work_authorization_by_job_country(self):
        label = "Are you legally authorized to work in the country where the job is located?"
        self.assertEqual(one(control(label, "custom-dropdown", True), location="Austin, TX"), answer("Yes"))
        self.assertEqual(one(control(label, "custom-dropdown", True), location=None), answer("Yes"))
        self.assertEqual(one(control(label, "custom-dropdown", True), location="London, United Kingdom"), answer("No"))
        sponsor = "Will you now or in the future require sponsorship to work in the country where the job is located?"
        self.assertEqual(one(control(sponsor, "custom-dropdown", True), location="Toronto, Canada"), answer("Yes"))
        self.assertEqual(one(control(sponsor, "custom-dropdown", True), location="New York, NY; London"), answer("No"))
        self.assertEqual(one(control("Are you authorized to work in the US?", "custom-dropdown", True),
                             location="Berlin, Germany"), answer("Yes"))

    def test_named_country(self):
        self.assertEqual(one(control("Are you based in Japan?*", "custom-dropdown", True)), answer("No"))
        self.assertEqual(one(control("Are you a Singapore citizen?", "select-one", True, options=["Yes", "No"])), answer("No"))

    def test_other_facts(self):
        cases = [
            (control("Have you ever worked for Acme before?", "select-one", True, options=["Yes", "No"]), "No"),
            (control("Are you at least 18?", "select-one", True, options=["Yes", "No"]), "Yes"),
            (control("Do you hold an active security clearance?", "select-one", True, options=["Yes", "No"]), "No"),
            (control("Are you eligible to obtain a security clearance?", "select-one", True, options=["Yes", "No"]), "Yes"),
            (control("Are you bound by a non-compete agreement?", "select-one", True, options=["Yes", "No"]), "No"),
            (control("Are you willing to work in our New York office 3 days a week?", "select-one", True,
                     options=["Yes", "No"]), "Yes"),
            (control("Years of relevant experience", "select-one", True, options=["0-1", "2-4", "5+"]), "2-4"),
            (control("What is your notice period?", "select-one", True, options=["2 weeks", "1 month", "3 months"]), "2 weeks"),
            (control("When can you start?", "select-one", True, options=["May 2027", "June 2027", "July 2027"]), "June 2027"),
            (control("Current company"), "Example Labs"),
            (control("Current job title"), "Engineer"),
            (control("Years of relevant experience", "number"), "2.8"),
            (control("Years of relevant experience"), "2.8 years"),
            (control("Time zone", "select-one", options=["Eastern Time", "Pacific Time"]), "Pacific Time"),
        ]
        for field, value in cases:
            self.assertEqual(one(field), answer(value), field["label"])
        row = one(*radios("Languages spoken", ["English", "Spanish", "French"], kind="checkbox"))
        self.assertEqual(row["members"], {"english": "selected", "spanish": "unselected", "french": "unselected"})


class Flags(unittest.TestCase):
    def test_unmatched_and_contested_rows_are_flagged_not_guessed(self):
        _, flags = key(control("What is your favourite colour?", required=True))
        self.assertIn("what is your favourite colour?", flags)
        _, flags = key(control("Do you require sponsorship to work in the UK?", "select-one", True, options=["Yes", "No"]))
        self.assertTrue(flags)
        _, flags = key(control("Gender", "select-one", options=["Male", "Prefer not to say", "Decline to answer"]))
        self.assertTrue(flags)
        _, flags = key(control("Sponsorship needed?", "select-one", True, options=["Yes", "No"]), location="Remote")
        self.assertTrue(flags)


if __name__ == "__main__":
    unittest.main()
