# Copyright (C) 2026 ApplyPilot contributors
# SPDX-License-Identifier: AGPL-3.0-only
"""Keep native choices separate from free-text narrative handling."""

_STRUCTURED_CHOICE_CONTROLS = frozenset({
    "checkbox", "radio", "select", "select-one", "select-multiple",
    "combobox", "custom-dropdown", "multi-select", "button-choice",
})


def is_structured_choice_control(control_type: object) -> bool:
    """A question beginning with 'How' does not turn its choices into an essay."""
    return isinstance(control_type, str) and control_type in _STRUCTURED_CHOICE_CONTROLS
