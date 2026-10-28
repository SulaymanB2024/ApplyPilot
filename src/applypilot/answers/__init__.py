# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Truth-preserving answers for application questions.

This package is licensed under the GNU Affero General Public License v3.0.
"""

from .bank import AnswerBank
from .models import Answer, AnswerSource, AnswerStatus, Question, QuestionKind
from .service import AnswerService, DecisionModel, TEXT_RULES
from .capture import CaptureKind, CaptureProposal, CaptureTarget, apply_proposal, capture_proposals

__all__ = [
    "Answer",
    "AnswerBank",
    "AnswerService",
    "AnswerSource",
    "AnswerStatus",
    "DecisionModel",
    "Question",
    "QuestionKind",
    "TEXT_RULES",
    "CaptureKind",
    "CaptureProposal",
    "CaptureTarget",
    "apply_proposal",
    "capture_proposals",
]
