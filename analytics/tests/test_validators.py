from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from analytics.effort_proxies import EffortPanelValidationError, validate_effort_panel


def _ok_panel() -> pd.DataFrame:
    months = pd.date_range("2018-01-01", periods=24, freq="MS")
    return pd.DataFrame(
        {
            "domain_id": "swe",
            "month": months,
            "effort_primary": np.linspace(100, 50, 24),
            "effort_indexed": np.linspace(100, 50, 24),
            "capability_index": np.linspace(0.0, 0.6, 24),
            "is_post_ai": [False] * 12 + [True] * 12,
        },
    )


def test_validator_passes_clean_panel() -> None:
    validate_effort_panel(_ok_panel())


def test_validator_detects_negative_effort() -> None:
    p = _ok_panel()
    p.loc[0, "effort_primary"] = -1.0
    with pytest.raises(EffortPanelValidationError):
        validate_effort_panel(p)


def test_validator_detects_kappa_out_of_range() -> None:
    p = _ok_panel()
    p.loc[0, "capability_index"] = 1.5
    with pytest.raises(EffortPanelValidationError):
        validate_effort_panel(p)


def test_validator_detects_gap() -> None:
    p = _ok_panel()
    p = p.drop(p.index[5]).reset_index(drop=True)
    with pytest.raises(EffortPanelValidationError):
        validate_effort_panel(p)
