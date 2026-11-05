"""Use the operational Terra planner in guarded qualification runs."""

from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any
from weakref import finalize

from applypilot.answers import AnswerBank
from applypilot.answers.response_policy import load_response_policy
from applypilot.apply.field_resolver import CodexResolver
from applypilot.copilot import FormAssistant
from applypilot.copilot.settings import CopilotSettings
from applypilot.copilot.terra import TerraFormAssistant
from applypilot.fill_path import effective_fill_path_sha256
from applypilot.terra_policy import TerraPolicy


@contextmanager
def benchmark_policy_context(output_dir: Path, *, app_dir: Path | None = None) -> Iterator[Path]:
    """Use only the declared non-secret policy directory or fresh empty defaults."""
    if app_dir is not None:
        selected = Path(app_dir).expanduser().resolve()
        if not selected.is_dir():
            raise ValueError("execution policy directory must already exist")
        yield selected
        return
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="benchmark-policy-", dir=output_dir) as directory:
        yield Path(directory)


def _settings(app_dir: Path | None) -> CopilotSettings:
    settings = CopilotSettings.load(Path(app_dir)) if app_dir is not None else CopilotSettings()
    return settings.model_copy(update={"auto_submit": False, "daily_submit_cap": 0})


def benchmark_execution_header(app_dir: Path, *, policy: TerraPolicy | None) -> dict[str, Any]:
    """Identify the policy actually exercised; accounts stay unexercised."""
    settings = _settings(app_dir)
    # An omitted --terra-policy constructs the base planner even if the
    # explicitly selected directory contains an enabled operational policy.
    selected = policy if policy is not None else TerraPolicy()
    return {
        "fill_path_sha256": effective_fill_path_sha256(app_dir, terra_policy=selected),
        "execution_policy": {
            "automatic_grounded_narratives": settings.automatic_grounded_narratives,
            "automatic_employer_accounts": settings.automatic_employer_accounts,
            "automatic_application_answers": settings.automatic_application_answers,
            "autonomous_answering_enabled": load_response_policy(app_dir, settings=settings).enabled,
            "employer_account_flows_exercised": False,
        },
    }


def make_assistant(*, profile: dict[str, Any], worker_root: Path, policy: TerraPolicy | None,
                   resolvers: dict[str, CodexResolver], answer_bank: AnswerBank | None = None,
                   app_dir: Path | None = None) -> FormAssistant:
    settings = _settings(app_dir)
    if policy is None:
        return FormAssistant(answer_bank=answer_bank, settings=settings, app_dir=app_dir)
    temporary = None
    if app_dir is None:
        Path(worker_root).mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(prefix="benchmark-policy-", dir=worker_root)
        app_dir = Path(temporary.name)
    assistant = TerraFormAssistant(policy=policy, fact_profile=profile, worker_root=worker_root,
                                   resolvers=resolvers, answer_bank=answer_bank, settings=settings,
                                   policy_app_dir=app_dir)
    # Retain the empty context for this planner's lifetime, including evidence
    # planning, then clean only this benchmark-owned scratch.
    if temporary is not None:
        finalize(assistant, temporary.cleanup)
    return assistant


def evidence_plan(assistant: FormAssistant, *args: Any, **kwargs: Any) -> Any:
    """Preflight and reporting may reuse validated cache, never make predictions."""
    if isinstance(assistant, TerraFormAssistant):
        kwargs["allow_model_call"] = False
    return assistant.plan(*args, **kwargs)
