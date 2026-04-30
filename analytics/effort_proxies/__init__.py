"""Effort proxy module.

Loads effort time series for a domain, applies indexing and validation,
and exposes a single function `load_effort_panel`.
"""

from .loaders import load_effort_panel
from .transforms import apply_baseline_index
from .validators import EffortPanelValidationError, validate_effort_panel

__all__ = [
    "EffortPanelValidationError",
    "apply_baseline_index",
    "load_effort_panel",
    "validate_effort_panel",
]
