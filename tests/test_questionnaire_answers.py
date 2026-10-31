# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
import json
import os
import stat

import pytest

from applypilot.profile_v2.answers import (FIELDS, TEMPLATE, _LINE, apply_overlay, build_overlay, import_answers,
                                            main, parse_answers, write_template)
from applypilot.profile_v2.migration import migrate_legacy_profile


def _filled(**answers: str) -> str:
    lines = []
    for line in TEMPLATE.splitlines():
        match = _LINE.match(line.strip())
        lines.append(f"`{match.group(1)}` answer: {answers[match.group(1)]}" if match and match.group(1) in answers else line)
    return "\n".join(lines) + "\n"


def test_every_mapped_key_is_asked_once_and_the_blank_template_answers_only_part_2a_defaults():
    keys = [match.group(1) for line in TEMPLATE.splitlines() if (match := _LINE.match(line.strip()))]
    assert len(keys) == len(set(keys)) and set(FIELDS) <= set(keys)
    assert {f"q{n:02d}" for n in range(1, 39)} <= {key.split(".")[0] for key in keys} and "q17a.arbitration" in keys
    defaults = parse_answers(TEMPLATE)
    assert set(defaults) == {"q16.sexual_orientation", "q16.transgender_identity", "q17.ai_policy", "q17.privacy",
                             "q17.linked_document", "q17a.arbitration", "q18.recording", "q19.opt_ins",
                             "q20.cover_letter_when_required", "q21.when_optional", "q31.tick_certification_on_autosubmit"}
    overlay, kept, errors = build_overlay(defaults)
    assert errors == [] and overlay["standing"]["consents"] == {
        "privacy_acknowledgement": True, "arbitration": True, "recording_consent": False, "marketing_opt_in": False}


def test_answers_are_typed_and_bad_ones_are_named_by_key_only():
    overlay, kept, errors = build_overlay({"q07.office_days": "3", "q35.citizenships": "United States; Canada",
                                           "q08.earliest_start": "June 1", "q32.non_compete": "maybe",
                                           "q03.skills": "Python 3 years"})
    assert overlay == {"screening": {"max_in_office_days_per_week": 3, "citizenships": ["United States", "Canada"]}}
    assert kept == ["q03.skills"]
    assert errors == ["q08.earliest_start: expected a date as YYYY-MM-DD", "q32.non_compete: expected yes or no"]


def test_import_writes_a_private_overlay_reports_field_names_and_never_a_value(tmp_path, capsys):
    answers, overlay = tmp_path / "answers.md", tmp_path / "overlay.json"
    answers.write_text(_filled(**{"q05.pronouns": "secret-pronoun-value", "q07.office_days": "4",
                                  "q12.employers": "Hidden Employer Inc"}))
    os.chmod(answers, 0o600)
    assert main(["import", "--answers", str(answers), "--overlay", str(overlay)]) == 0
    printed = capsys.readouterr().out
    assert "contact.pronouns" in printed and "screening.max_in_office_days_per_week" in printed
    assert "secret-pronoun-value" not in printed and "Hidden Employer" not in printed and " 4" not in printed.split(":")[-1]
    assert stat.S_IMODE(overlay.stat().st_mode) == 0o600
    assert json.loads(overlay.read_text())["contact"]["pronouns"] == "secret-pronoun-value"
    again = import_answers(answers, overlay)
    assert again["changed"] == [] and not again["written"]  # importing the same answers changes nothing


def test_import_refuses_an_answers_file_others_can_read(tmp_path):
    answers = tmp_path / "answers.md"
    answers.write_text(TEMPLATE)
    os.chmod(answers, 0o644)
    with pytest.raises(PermissionError):
        import_answers(answers, tmp_path / "overlay.json")


def test_the_template_is_written_private_and_never_over_his_answers(tmp_path):
    path = tmp_path / "questionnaire-answers.md"
    write_template(path)
    assert stat.S_IMODE(path.stat().st_mode) == 0o600 and path.read_text() == TEMPLATE
    path.write_text("his answers")
    with pytest.raises(FileExistsError):
        write_template(path)
    assert path.read_text() == "his answers"


def test_the_overlay_sits_on_top_of_his_legacy_profile_without_touching_the_rest():
    legacy = migrate_legacy_profile({"personal": {"full_name": "Morgan Example", "email": "m@example.test"},
                                     "availability": {"willing_to_relocate": True, "preferred_locations": ["Austin, TX"]}})
    profile = apply_overlay(legacy, {"contact": {"pronouns": "they/them"},
                                     "standing": {"consents": {"arbitration": True}},
                                     "relocation": {"remote_preference": "hybrid"}})
    assert profile.contact.pronouns == "they/them" and profile.contact.email == "m@example.test"
    assert profile.standing.consents.arbitration is True and profile.relocation.destinations == ["Austin, TX"]
    assert apply_overlay(legacy, {}) is legacy
