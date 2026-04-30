"""Pre-flight validators for effort panels.

`validate_effort_panel` raises if any pre-registered invariant is violated.
The estimator refuses to run on invalid input.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_COLS = (
    "domain_id",
    "month",
    "effort_primary",
    "effort_indexed",
    "capability_index",
    "is_post_ai",
)


class EffortPanelValidationError(ValueError):
    """Raised when an effort panel violates pre-registered invariants."""


def validate_effort_panel(panel: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLS if c not in panel.columns]
    if missing:
        msg = f"effort panel missing columns: {missing}"
        raise EffortPanelValidationError(msg)

    if panel["effort_primary"].isna().any():
        raise EffortPanelValidationError("effort_primary contains NaN.")
    if (panel["effort_primary"] < 0).any():
        raise EffortPanelValidationError("effort_primary contains negative values.")
    if panel["capability_index"].isna().any():
        raise EffortPanelValidationError("capability_index contains NaN.")
    if not ((panel["capability_index"] >= 0) & (panel["capability_index"] <= 1)).all():
        raise EffortPanelValidationError("capability_index outside [0, 1].")

    months = pd.to_datetime(panel["month"]).sort_values().unique()
    expected = pd.date_range(months.min(), months.max(), freq="MS")
    if len(expected) != len(months):
        raise EffortPanelValidationError(
            f"effort panel has gaps: expected {len(expected)} months, found {len(months)}.",
        )
