# SPDX-License-Identifier: AGPL-3.0-only
"""Native-order parser only; these tests confer no response or write authority."""
from dataclasses import replace

import pytest

from applypilot.answers.conditionals import OrderedQuestion, preceding_parent_references, yes_followup_parent_count


@pytest.mark.parametrize("question,count", [
    ("If yes, please explain. *", 1),
    ("If you answered “Yes” to either of the questions above, please explain. *", 2),
    ("If you selected 'Yes' to both of the two questions above, provide details.", 2),
    ("If you answered Yes to the previous question, explain.", 1),
    ("If yes please specify", 1),
    ("If no, please explain", None),
    ("If yes to any of the questions above, explain", None),
    ("If yes to all questions above, explain", None),
    ("If yes to either of the questions below, explain", None),
    ("If yes to question 4, explain", None),
    ("If yes to either of the questions previously asked, explain", None),
    ("If yes to either of the questions above or you know an employee, explain", None),
    ("If yes, explain. If no, list your current employer.", None),
    ("If you answered Yes to the previous question unless already reviewed, explain", None),
    ("Additional information: If yes, explain", None),
    ("Describe a project", None),
])
def test_explicit_parent_reference_grammar(question, count):
    assert yes_followup_parent_count(question) == count


def question(identifier, label="Earlier question"):
    return OrderedQuestion((identifier,), label, "custom-dropdown", 0, "https://employer.example/jobs/1",
                           "native-document-root")


def followup():
    return replace(question("explain"), question="If you answered “Yes” to either of the questions above, please explain. *",
                   control_type="textarea")


def test_exact_public_wording_refers_to_two_immediately_preceding_logical_questions():
    onsite, employment, family = [question(value) for value in ("onsite", "employment", "family")]
    references = preceding_parent_references([onsite, employment, family, followup()])
    assert references["explain"].parent_groups == (("employment",), ("family",))
    assert references["explain"].scope_id == "native-document-root"


def test_radio_members_count_as_one_native_question_and_intervening_controls_are_not_ignored():
    employment = replace(question("employment"), field_ids=("employment-yes", "employment-no"), control_type="radio")
    family = replace(question("family"), field_ids=("family-yes", "family-no"), control_type="radio")
    assert preceding_parent_references([employment, family, followup()])["explain"].parent_groups == (
        ("employment-yes", "employment-no"), ("family-yes", "family-no"),
    )
    barrier = replace(question("other"), question="", control_type="unknown")
    assert preceding_parent_references([employment, family, barrier, followup()])["explain"].parent_groups == (
        ("family-yes", "family-no"), ("other",),
    )  # A later fact qualifier must reject this; the parser must not skip it.


@pytest.mark.parametrize("change", ["frame", "url", "document", "root", "missing", "duplicate", "empty"])
def test_parent_candidates_never_cross_missing_or_changed_native_context(change):
    employment, family, child = question("employment"), question("family"), followup()
    if change == "frame":
        child = replace(child, frame_index=1)
    elif change == "url":
        child = replace(child, frame_url="https://employer.example/jobs/2")
    elif change in {"document", "root"}:
        child = replace(child, scope_id="different-" + change)
    elif change == "missing":
        child = replace(child, scope_id="")
    elif change == "duplicate":
        family = replace(family, field_ids=employment.field_ids)
    else:
        family = replace(family, field_ids=())
    assert preceding_parent_references([employment, family, child]) == {}


def test_a_return_to_the_same_url_cannot_resurrect_earlier_parent_order():
    employment, family, child = question("employment"), question("family"), followup()
    moved = replace(question("other-page"), frame_url="https://employer.example/jobs/2", scope_id="new-document")
    assert preceding_parent_references([employment, family, moved, child]) == {}
