"""Safe, verifiable browser form autofill primitives.

Copyright (C) 2026 ApplyPilot contributors
SPDX-License-Identifier: AGPL-3.0-only
"""

from .engine import AutofillEngine
from .models import AutofillSettings, FieldAction, FieldState, FieldStatus

__all__ = [
    "AutofillEngine",
    "AutofillSettings",
    "FieldAction",
    "FieldState",
    "FieldStatus",
]
