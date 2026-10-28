"""Fast, local, uncalibrated decisions over caller-supplied categories.

This module deliberately performs classification rather than text generation.  It
never loads a remote model or sends profile data outside the process.
"""

from .model import Decision, DecisionKind, decide

__all__ = ["Decision", "DecisionKind", "decide"]
