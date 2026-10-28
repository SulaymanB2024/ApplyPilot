# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
from pathlib import Path

from applypilot.answers import AnswerBank
from applypilot.answers.capture import CaptureKind, CaptureTarget, apply_proposal, capture_proposals
from applypilot.copilot.service import FieldProposal, FormPlan, JobContext
from applypilot.profile_v2 import ProfileV2


def field(field_id: str, value=None, *, slot="unknown", state="ready", label=None, reason=""):
    return FieldProposal(field_id, label or field_id, "#" + field_id, "", slot, state, reason, False,
                         value=value, answer_context_key="job:field")


def plan(*fields):
    return FormPlan(JobContext("https://example.test/job", "Example", "Engineer"), fields, None, "digest")


def action(field_id, value):
    return {"field": {"field_id": field_id}, "final_readback": {"found": True, "value": value}}


def test_classifies_correction_answer_and_clear_and_ignores_whitespace():
    proposals = capture_proposals(
        plan(field("name", "Morgan"), field("new", None, state="needs_review"), field("gone", "yes"),
             field("same", "Morgan Example")),
        [action("name", "Morgan Example"), action("new", "Own answer"), action("gone", ""),
         action("same", "  Morgan   Example ")],
    )
    assert {p.field_id: p.kind for p in proposals} == {
        "name": CaptureKind.CORRECTED, "new": CaptureKind.ANSWERED, "gone": CaptureKind.CLEARED,
    }


def test_transient_empty_uses_last_nonempty_value():
    proposal = capture_proposals(plan(field("q", "old")), [action("q", "new"), action("q", "")])[0]
    assert proposal.kind is CaptureKind.CORRECTED
    assert proposal.value == "new"


def test_caps_at_three_and_ranks_recurring_profile_facts_first():
    proposals = capture_proposals(
        plan(field("custom1"), field("custom2"), field("language", slot="screening.languages"),
             field("phone", slot="contact.phone"), field("custom3")),
        [action(name, name) for name in ("custom1", "custom2", "language", "phone", "custom3")],
    )
    assert [p.field_id for p in proposals] == ["language", "phone", "custom1"]
    assert all(p.target is CaptureTarget.PROFILE for p in proposals[:2])


def test_sensitive_and_consent_answers_stay_exact_context():
    proposals = capture_proposals(
        plan(field("citizenship", slot="screening.citizenships", label="Citizenship"),
             field("consent", slot="screening.languages", state="held_for_approval", label="I consent")),
        [action("citizenship", "Canadian"), action("consent", "Yes")],
    )
    assert all(p.target is CaptureTarget.ANSWER_BANK and not p.profile_path for p in proposals)
    assert all(p.sensitive for p in proposals)


def test_capture_does_not_write_until_explicit_apply(tmp_path: Path):
    bank_path = tmp_path / "answers.json"
    bank = AnswerBank(bank_path)
    profile = ProfileV2()
    exact, profile_change = capture_proposals(
        plan(field("custom", state="needs_review"),
             field("language", slot="screening.languages", state="needs_review")),
        [action("custom", "Hand written"), action("language", "English")],
    )[::-1]
    assert not bank_path.exists()
    assert profile.screening.languages == []
    apply_proposal(exact, answer_bank=bank)
    updated = apply_proposal(profile_change, profile=profile)
    assert bank_path.exists()
    assert bank.lookup("custom", "custom", context_key="job:field").value == "Hand written"
    assert updated.screening.languages == ["English"]
    assert profile.screening.languages == []
