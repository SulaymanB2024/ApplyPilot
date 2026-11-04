# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
import pytest

from benchmarks.public_postings.scoring_v2 import score_results


def control(identifier: str, label: str, section: str = "", control_type: str = "text") -> dict:
    return {"field_id_sha256": identifier, "label": label, "section_heading": section,
            "control_type": control_type}


@pytest.mark.parametrize("kind,value,correct", [("multi-select", ["English"], 1),
                                                  ("multi-select", ["English", "French"], 0),
                                                  ("multi-select", ["English", "English"], 0),
                                                  ("multi-select", [], 0), ("text", ["English"], 0)])
def test_single_chip_representation_preserves_key_and_control_denominator(kind, value, correct):
    expectations = {("tiny", "language"): {"category": "expected", "answer": "English"}}
    data = {"postings": [{"benchmark_id": "tiny", "ats": "greenhouse", "needs_review": 0,
                           "timing_ms": {"total": 1}, "controls": [control("language", "Language", control_type=kind)],
                           "audits": [{"field": {"field_id_sha256": "language"}, "final_verified": True,
                                       "final_readback": {"found": True, "value": value}}]}]}

    summary = score_results(data, expectations)["summary"]

    assert summary["observed"] == 1
    assert summary["correct"] == correct
    assert summary["missed"] == 1 - correct
    assert expectations[("tiny", "language")]["answer"] == "English"


def test_scores_verified_group_states_categories_and_missing_readbacks() -> None:
    expectations = {
        ("tiny-1", "language"): {"category": "expected", "answer": ["English"],
                                  "members": {"english": "selected", "french": "unselected",
                                              "spanish": "unselected"}},
        ("tiny-1", "email"): {"category": "expected", "answer": "morgan@example.test"},
        ("tiny-1", "privacy consent"): {"category": "held_for_approval"},
        ("tiny-1", "why us?"): {"category": "drafted"},
        ("tiny-1", "challenge"): {"category": "gated"},
    }
    data = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "lever", "needs_review": 3,
        "timing_ms": {"total": 1200},
        "controls": [
            control("en", "English", "Language", "checkbox"),
            control("fr", "French", "Language", "checkbox"),
            control("es", "Spanish", "Language", "checkbox"),
            control("email", "Email"), control("consent", "Privacy Consent", control_type="checkbox"),
            control("why", "Why us?", control_type="textarea"), control("gate", "Challenge"),
        ],
        "audits": [
            {"field": {"field_id_sha256": "en"}, "final_verified": True,
             "final_readback": {"found": True, "value": True}},
            {"field": {"field_id_sha256": "fr"}, "final_verified": True,
             "final_readback": {"found": True, "value": False}},
            # Spanish deliberately has no final readback: an assumed unchecked state must not score.
            {"field": {"field_id_sha256": "email"},
             "final_verified": True,
             "final_readback": {"found": True, "value": "morgan@example.test"}},
        ],
    }]}

    scored = score_results(data, expectations)

    assert scored["summary"] == {
        "correct": 2, "correct_unselected": 1, "held_for_approval": 1, "drafted": 1,
        "gated": 1, "missed": 1, "observed": 7, "unscorable": 0, "coverage": 3 / 7,
        "needs_review": 3, "needs_review_rate": 3 / 7, "median_time_per_application_ms": 1200.0,
    }
    assert scored["question_summary"] == {
        "correct": 1, "correct_unselected": 0, "held_for_approval": 1, "drafted": 1,
        "gated": 1, "missed": 1, "observed": 5,
    }


def test_empty_results_have_null_rates() -> None:
    summary = score_results({"postings": []}, {})["summary"]
    assert summary["observed"] == 0
    assert summary["coverage"] is None
    assert summary["needs_review_rate"] is None
    assert summary["median_time_per_application_ms"] is None


def _one_control_score(expectation: dict, value: str, *, options: list[str] | None = None,
                       control_type: str = "custom-dropdown") -> str:
    field = control("field", "Question", control_type=control_type)
    field["options"] = options or []
    data = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "greenhouse", "controls": [field],
        "audits": [{"field": {"field_id_sha256": "field"},
                    "final_verified": True,
                    "final_readback": {"found": True, "selected_label": value}}],
    }]}
    return score_results(data, {("tiny-1", "question"): expectation})["controls"][0]["category"]


def test_decline_category_requires_observed_decline_option() -> None:
    expectation = {"category": "expected", "decline": True}

    assert _one_control_score(
        expectation, "I prefer not to say", options=["Female", "I prefer not to say"]
    ) == "correct"
    assert _one_control_score(
        expectation, "Female", options=["Female", "I prefer not to say"]
    ) == "missed"
    # A combobox's options exist only while it is open, so passive rediscovery
    # records none; a verified committed decline value is still credited.
    assert _one_control_score(expectation, "Decline to answer", options=[]) == "correct"
    assert _one_control_score(expectation, "Female", options=[]) == "missed"
    # A native select's options are always observable, so they must include it.
    assert _one_control_score(expectation, "Decline to answer", options=[], control_type="select-one") == "missed"


def test_numeric_bucket_expectation_matches_range_label() -> None:
    expectation = {"category": "expected", "numeric_range": 2.8}

    assert _one_control_score(expectation, "2-4", options=["0-1", "2-4", "5-7"]) == "correct"
    assert _one_control_score(expectation, "5-7", options=["0-1", "2-4", "5-7"]) == "missed"


def test_language_group_scores_selected_and_unselected_members() -> None:
    expectations = {("tiny-1", "languages"): {
        "category": "expected", "answer": ["English (ENG)"],
        "members": {"english (eng)": "selected", "other": "unselected"},
    }}
    data = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "lever",
        "controls": [control("english", "English (ENG)", "Languages", "checkbox"),
                     control("other", "Other", "Languages", "checkbox")],
        "audits": [
            {"field": {"field_id_sha256": "english"},
             "final_verified": True,
             "final_readback": {"found": True, "checked": True}},
            {"field": {"field_id_sha256": "other"},
             "final_verified": True,
             "final_readback": {"found": True, "checked": False}},
        ],
    }]}

    assert [row["category"] for row in score_results(data, expectations)["controls"]] == [
        "correct", "correct_unselected"
    ]


def test_file_name_expectation_matches_readback() -> None:
    expectation = {"category": "expected", "answer": "morgan-example-resume.pdf"}

    assert _one_control_score(expectation, "morgan-example-resume.pdf") == "correct"
    assert _one_control_score(expectation, "different-resume.pdf") == "missed"


def _radio(identifier: str, label: str) -> dict:
    field = control(identifier, label, "Are you authorized?", "radio")
    field.update({"stable_key_sha256": "key-" + identifier, "frame_index": 0})
    return field


RADIO_EXPECTATIONS = {("tiny-1", "are you authorized?"): {
    "category": "expected", "answer": ["Yes"], "members": {"yes": "selected", "no": "unselected"}}}


def test_unwritten_unselected_option_counts_only_when_the_answer_is_verified() -> None:
    yes, no = _radio("yes", "Yes"), _radio("no", "No")
    answered = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "lever", "controls": [yes, no],
        "audits": [{"field": yes, "final_verified": True, "final_readback": {"found": True, "value": True}}],
        "member_readbacks": [{"field": no, "checked": False}],
    }]}
    assert [row["category"] for row in score_results(answered, RADIO_EXPECTATIONS)["controls"]] == [
        "correct", "correct_unselected"]

    unanswered = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "lever", "controls": [yes, no], "audits": [],
        "member_readbacks": [{"field": yes, "checked": False}, {"field": no, "checked": False}],
    }]}
    assert [row["category"] for row in score_results(unanswered, RADIO_EXPECTATIONS)["controls"]] == [
        "missed", "missed"]


def test_claims_join_by_selector_identity_when_the_label_changes() -> None:
    claimed = {"field_id_sha256": "label-before", "stable_key_sha256": "resume-input", "frame_index": 0,
               "label": "Resume/CV", "section_heading": "Resume/CV", "control_type": "file"}
    final = dict(claimed, field_id_sha256="label-after", label="Resume/CV morgan-example-resume.pdf")
    data = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "lever", "controls": [final],
        "audits": [{"field": claimed, "final_verified": True,
                    "final_readback": {"found": True, "files": ["morgan-example-resume.pdf"]}}],
    }]}
    expectations = {("tiny-1", "resume/cv"): {"category": "expected", "answer": "morgan-example-resume.pdf"}}
    assert score_results(data, expectations)["controls"][0]["category"] == "correct"


def _held_and_drafted(consent_readback, draft_readback, *, approve: bool = True) -> dict:
    consent = {"field_id_sha256": "c", "stable_key_sha256": "consent", "frame_index": 0,
               "label": "I certify the information is true", "section_heading": "", "control_type": "checkbox"}
    essay = {"field_id_sha256": "e", "stable_key_sha256": "essay", "frame_index": 0,
             "label": "Why do you want to join?", "section_heading": "", "control_type": "textarea"}
    posting = {"benchmark_id": "tiny-1", "ats": "greenhouse", "controls": [consent, essay], "audits": []}
    if approve:
        posting["approvals"] = [{"field": consent, "kind": "consent", "approved": True},
                                {"field": essay, "kind": "draft", "approved": "I build careful tools."}]
        posting["approval_audits"] = [
            {"field": consent, "final_verified": True, "final_readback": {"found": True, "value": consent_readback}},
            {"field": essay, "final_verified": True, "final_readback": {"found": True, "value": draft_readback}},
        ]
    return {"postings": [posting]}


AFTER_EXPECTATIONS = {("tiny-1", "i certify the information is true"): {"category": "held_for_approval"},
                      ("tiny-1", "why do you want to join?"): {"category": "drafted"}}


def test_after_approval_counts_only_exact_approved_readbacks() -> None:
    exact = score_results(_held_and_drafted(True, "I build careful tools."), AFTER_EXPECTATIONS)
    assert [row["category"] for row in exact["controls"]] == ["held_for_approval", "drafted"]
    assert exact["summary"]["coverage"] == 0
    assert exact["after_approval"]["covered"] == 2 and exact["after_approval"]["coverage"] == 1

    edited = score_results(_held_and_drafted(True, "Something else."), AFTER_EXPECTATIONS)
    assert edited["after_approval"]["covered"] == 1

    unapproved = score_results(_held_and_drafted(True, "I build careful tools.", approve=False), AFTER_EXPECTATIONS)
    assert unapproved["after_approval"]["covered"] == 0


def test_a_reviewed_blank_counts_only_when_untouched_optional_and_read_back_empty() -> None:
    expectations = {("tiny-6", "legal name (if different)"): {"category": "expected", "blank": True}}

    def scored(control_extra: dict, posting_extra: dict) -> str:
        field = {**control("legal", "Legal name (if different)"), "required": False, **control_extra}
        data = {"postings": [{"benchmark_id": "tiny-6", "ats": "greenhouse", "controls": [field], **posting_extra}]}
        return score_results(data, expectations)["controls"][0]["category"]

    empty = {"blank_readbacks": [{"field": {"field_id_sha256": "legal"}, "empty": True}]}
    assert scored({}, empty) == "correct_unselected"
    assert scored({"required": True}, empty) == "missed"
    assert scored({}, {"blank_readbacks": [{"field": {"field_id_sha256": "legal"}, "empty": False}]}) == "missed"
    assert scored({}, {}) == "missed"
    written = {**empty, "audits": [{"field": {"field_id_sha256": "legal"}, "final_verified": True,
                                    "final_readback": {"found": True, "value": "Pat Example"}}]}
    assert scored({}, written) == "missed"


def test_a_per_load_board_id_does_not_change_the_question_key() -> None:
    from benchmarks.public_postings.scoring_v2 import _key
    assert _key("Email (required) 2279566d") == _key("Email (required) 0bf4dd5f") == "email (required)"
    assert _key("Employee ID deadbeef") == "employee id deadbeef"  # letters only: a word, not an id
    assert _key("Cover letter 37671015") == _key("Cover Letter 2e962bcc") == "cover letter"  # all digits: still an id
    expectations = {("tiny-7", "email (required)"): {"category": "expected", "answer": "morgan@example.test"}}
    data = {"postings": [{"benchmark_id": "tiny-7", "ats": "greenhouse",
                          "controls": [{**control("e", "Email (required) 45b13f2b"), "stable_key_sha256": "k"}],
                          "audits": [{"field": {"field_id_sha256": "other", "stable_key_sha256": "k"}, "final_verified": True,
                                      "final_readback": {"found": True, "value": "morgan@example.test"}}]}]}
    row = score_results(data, expectations)["controls"][0]
    assert (row["category"], row["identity"]) == ("correct", "0|k")


def test_a_renamed_full_name_field_keeps_its_key_row() -> None:
    from benchmarks.public_postings.scoring_v2 import expectation_row
    full = {("tiny-8", "full name"): {"category": "expected", "answer": "Morgan Example"}}
    assert expectation_row(full, "tiny-8", "name") == full[("tiny-8", "full name")]
    both = {**full, ("tiny-8", "name"): {"category": "expected", "answer": "Mo"}}
    assert expectation_row(both, "tiny-8", "name")["answer"] == "Mo"  # an exact row always wins
    assert expectation_row(full, "tiny-8", "first name") is None
    data = {"postings": [{"benchmark_id": "tiny-8", "ats": "lever",
                          "controls": [{**control("n", "Name"), "stable_key_sha256": "k"}],
                          "audits": [{"field": {"stable_key_sha256": "k"}, "final_verified": True,
                                      "final_readback": {"found": True, "value": "Morgan Example"}}]}]}
    assert score_results(data, full)["controls"][0]["category"] == "correct"


def test_a_location_typeahead_is_scored_by_place_identity_not_by_string() -> None:
    from benchmarks.public_postings.scoring_v2 import identifies_place
    place = ("san francisco", "california", "united states")
    assert identifies_place("San Francisco, California, United States", place)  # Greenhouse's label
    assert identifies_place("San Francisco, CA, USA", place)  # Lever's label
    for other in ("San Francisco", "San Francisco, TX, USA", "San Francisco, Agusan Del Sur, Caraga, PHL",
                  "San Francisco Bay Area", "Mission District, San Francisco, CA",
                  "San Francisco, California, United States, North America", "South San Francisco, CA, USA"):
        assert not identifies_place(other, place), other
    keys = {("tiny-9", "location (city)"): {"category": "expected", "answer": "San Francisco"},
            ("tiny-9", "current location"): {"category": "expected", "answer": "San Francisco, California, United States"},
            ("tiny-9", "location"): {"category": "expected", "answer_prefix": "San Francisco"}}
    def scored(label, value):
        data = {"postings": [{"benchmark_id": "tiny-9", "ats": "greenhouse",
                              "controls": [{**control("l", label, control_type="location-autocomplete"), "stable_key_sha256": "k"}],
                              "audits": [{"field": {"stable_key_sha256": "k"}, "final_verified": True,
                                          "final_readback": {"found": True, "value": value}}]}]}
        return score_results(data, keys)["controls"][0]["category"]
    assert scored("Location (City)", "San Francisco, California, United States") == "correct"
    assert scored("Current location", "San Francisco, CA, USA") == "correct"
    assert scored("Location", "San Francisco, CA, USA") == "correct"
    assert scored("Location (City)", "San Francisco") == "missed"  # a city alone does not identify the place
    assert scored("Location", "San Francisco, TX, USA") == "missed"  # a prefix match is not enough


def test_unscorable_rows_leave_every_rate_and_are_counted_per_ats() -> None:
    # Addendum v4b B1: a row whose answer depends on uncaptured menu options is reported, not scored.
    scorable, uncaptured = control("a", "Question"), control("b", "Other question")
    scorable["options"], uncaptured["options"] = ["Yes", "No"], []
    data = {"postings": [{
        "benchmark_id": "tiny-1", "ats": "greenhouse", "controls": [scorable, uncaptured],
        "audits": [{"field": {"field_id_sha256": "a"}, "final_verified": True,
                    "final_readback": {"found": True, "selected_label": "Yes"}}],
    }]}
    expectations = {("tiny-1", "question"): {"category": "expected", "answer": "Yes"},
                    ("tiny-1", "other question"): {"category": "expected", "answer": "Decline",
                                                   "unscorable": "options not captured"}}
    scored = score_results(data, expectations)
    assert [row["category"] for row in scored["controls"]] == ["correct"]
    assert scored["summary"]["observed"] == 1 and scored["summary"]["unscorable"] == 1
    assert scored["summary"]["coverage"] == 1.0
    assert scored["by_ats"]["greenhouse"]["unscorable"] == 1 and scored["by_ats"]["greenhouse"]["observed"] == 1
