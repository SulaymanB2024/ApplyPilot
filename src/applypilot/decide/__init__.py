# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Fast, local, calibrated decisions over caller-supplied categories.

This module deliberately performs classification rather than text generation.  It
never loads a remote model or sends profile data outside the process.
"""

from .model import Decision, DecisionKind, decide

__all__ = ["Decision", "DecisionKind", "decide"]
