# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from benchmarks.public_postings.scoring_v2 import score_results


def control(identifier: str, label: str, section: str = "", control_type: str = "text") -> dict:
    return {"field_id_sha256": identifier, "label": label, "section_heading": section,
            "control_type": control_type}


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
            {"field": {"field_id_sha256": "en"}, "final_readback": {"found": True, "value": True}},
            {"field": {"field_id_sha256": "fr"}, "final_readback": {"found": True, "value": False}},
            # Spanish deliberately has no final readback: an assumed unchecked state must not score.
            {"field": {"field_id_sha256": "email"},
             "final_readback": {"found": True, "value": "morgan@example.test"}},
        ],
    }]}

    scored = score_results(data, expectations)

    assert scored["summary"] == {
        "correct": 2, "correct_unselected": 1, "held_for_approval": 1, "drafted": 1,
        "gated": 1, "missed": 1, "observed": 7, "coverage": 3 / 7,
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
