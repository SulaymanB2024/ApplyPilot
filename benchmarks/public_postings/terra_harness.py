"""Use the operational Terra planner in guarded qualification runs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from applypilot.answers import AnswerBank
from applypilot.apply.field_resolver import CodexResolver
from applypilot.copilot import FormAssistant
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.terra_policy import TerraPolicy


def make_assistant(*, profile: dict[str, Any], worker_root: Path, policy: TerraPolicy | None,
                   resolvers: dict[str, CodexResolver], answer_bank: AnswerBank | None = None) -> FormAssistant:
    if policy is None:
        return FormAssistant(answer_bank=answer_bank)
    return TerraFormAssistant(policy=policy, fact_profile=profile, worker_root=worker_root,
                              resolvers=resolvers, answer_bank=answer_bank)


def evidence_plan(assistant: FormAssistant, *args: Any, **kwargs: Any) -> Any:
    """Preflight and reporting may reuse validated cache, never make predictions."""
    if isinstance(assistant, TerraFormAssistant):
        kwargs["allow_model_call"] = False
    return assistant.plan(*args, **kwargs)
