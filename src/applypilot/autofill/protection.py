# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""One passive-context boundary for active option inspection."""
import re
from .models import FieldState

_PROTECTED = re.compile(
    r"\b(certif\w*|attest|consent|agree|acknowledge|confirm|i understand|arbitration|privacy|terms|signature|"
    r"opt[ -]?in|sms|whats\s*app|ssn|social security|password|gender|race|ethnic\w*|hispanic|latin[oa]x?|"
    r"indigenous|pronouns?|veteran\w*|disabil\w*|citizen\w*|religion|sexual|date of birth|marital|pregnan\w*|"
    r"not a bot auto-applying|figure out the correct secret)\b", re.I,
)


def protected_option_field(field: FieldState) -> bool:
    return bool(_PROTECTED.search(" ".join((field.label, field.section_heading, field.nearby_text))))
