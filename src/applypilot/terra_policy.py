"""Applicant-owned bounds for Terra in the operational form runner."""

from __future__ import annotations

import hashlib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from applypilot.model_routing import APPLY_FIELD_ROUTE

POLICY_FILENAME = "autopilot-terra.json"


class TerraPolicy(BaseModel):
    """No model calls occur until the applicant explicitly enables this policy."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    enabled: StrictBool = False
    model: str = Field(default=APPLY_FIELD_ROUTE.requested_model, pattern=r"^gpt-[\w.]+-terra$")
    effort: str = Field(default=APPLY_FIELD_ROUTE.requested_effort, pattern=r"^(low|medium|high|xhigh|max|ultra)$")
    max_calls_per_job: int = Field(default=1, ge=1, le=2, strict=True)
    timeout_seconds: float = Field(default=45.0, gt=0, le=60)

    def fingerprint(self) -> str:
        """An enabled model policy changes the code-and-policy qualification pin."""
        return hashlib.sha256(self.model_dump_json().encode()).hexdigest() if self.enabled else ""

    def code_pin(self, code: str) -> str:
        policy = self.fingerprint()
        return hashlib.sha256((code + ":" + policy).encode()).hexdigest() if policy else code


def load_terra_policy(app_dir: Path) -> TerraPolicy:
    path = Path(app_dir) / POLICY_FILENAME
    return TerraPolicy.model_validate_json(path.read_text()) if path.exists() else TerraPolicy()
