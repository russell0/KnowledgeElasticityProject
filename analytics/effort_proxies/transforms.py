"""Transformation helpers for effort panels."""
from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd


def apply_baseline_index(
    panel: pd.DataFrame,
    *,
    effort_col: str = "effort_primary",
    baseline_end: date = date(2022, 10, 1),
) -> pd.Series:
    """Return the effort series indexed to its mean over the pre-AI baseline.

    The output is a Series of the same length as the panel, where 100 = the
    pre-AI baseline mean. Standardization uses pre-AI period means and SDs
    per pre-registration §3.4.3.
    """
    pre_mask = pd.to_datetime(panel["month"]).dt.date <= baseline_end
    if not pre_mask.any():
        msg = "No baseline observations in panel."
        raise ValueError(msg)
    baseline_mean = float(panel.loc[pre_mask, effort_col].mean())
    if baseline_mean <= 0:
        msg = "Baseline mean is non-positive; cannot index."
        raise ValueError(msg)
    return 100.0 * panel[effort_col] / baseline_mean


def log_effort(panel: pd.DataFrame, *, effort_col: str = "effort_primary") -> np.ndarray:
    """Return log(effort), with explicit handling of zeros."""
    s = panel[effort_col].to_numpy()
    if (s <= 0).any():
        msg = "Cannot take log of non-positive effort values."
        raise ValueError(msg)
    return np.log(s)
