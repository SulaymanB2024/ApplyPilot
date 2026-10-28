import time

import pytest

from applypilot.decide import DecisionKind, decide


def test_profile_slot_uses_inference_time_categories():
    result = decide("profile_slot", "Applicant e-mail address", ["phone", "email", "city"])

    assert result["label"] == "email"
    assert 0.5 < result["probability"] <= 1.0
    assert [item["label"] for item in result["alternatives"]] == ["city", "phone"]
    assert abs(result["probability"] + sum(x["probability"] for x in result["alternatives"]) - 1) < 1e-5


def test_option_matches_profile_backed_description():
    result = decide(
        DecisionKind.OPTION,
        {
            "field": "Preferred work arrangement",
            "profile": "The example candidate prefers remote work",
            "label_descriptions": {
                "Remote": "remote work from home",
                "Office": "in person office",
            },
        },
        ["Office", "Remote"],
    )

    assert result["label"] == "Remote"


def test_evidence_puts_forward_only_a_supplied_profile_fact():
    result = decide(
        "evidence",
        "The role needs Python data pipelines and SQL",
        ["Python data pipelines", "Retail scheduling", "Public speaking"],
    )

    assert result["label"] == "Python data pipelines"
    assert result["label"] in {"Python data pipelines", "Retail scheduling", "Public speaking"}


def test_sensitive_answer_abstains_and_never_infers_authorization():
    result = decide(
        "option",
        "Will you require visa sponsorship? Profile has no confirmed answer.",
        ["yes", "no", "needs_review"],
    )
    assert result["label"] == "needs_review"

    with pytest.raises(ValueError, match="needs_review"):
        decide("option", "Are you legally authorized to work?", ["yes", "no"])


@pytest.mark.parametrize("labels", [[], ["same", "same"], ["ok", ""]])
def test_invalid_categories_are_rejected(labels):
    with pytest.raises(ValueError):
        decide("profile_slot", "field", labels)


def test_cpu_inference_is_under_thirty_ms_per_decision():
    labels = ["email", "phone", "city", "postal_code", "linkedin_url"]
    for _ in range(20):
        decide("profile_slot", "Contact email address", labels)

    started = time.perf_counter()
    for _ in range(2_000):
        decide("profile_slot", "Contact email address", labels)
    milliseconds = (time.perf_counter() - started) * 1_000 / 2_000

    assert milliseconds < 30


def test_dynamic_language_options_keep_c_cpp_and_csharp_distinct():
    for language in ['C','C++','C#']:
        result=decide('option',f'Applicant-confirmed preferred interview language: {language}.',['C','C++','C#'])
        assert result['label']==language
