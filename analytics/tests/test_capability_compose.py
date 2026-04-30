"""Unit tests for capability composition."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from analytics.capability_index import (
    CapabilityValidationError,
    compose_capability,
    validate_capability_components,
)


def _panel(n: int = 12) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "capability_benchmark": np.linspace(0.1, 0.9, n),
            "capability_adoption":  np.linspace(0.0, 0.8, n),
            "capability_expert":    np.linspace(0.05, 0.85, n),
        },
    )


def test_compose_returns_correct_mean() -> None:
    p = _panel()
    kappa = compose_capability(p)
    expected = (p["capability_benchmark"] + p["capability_adoption"] + p["capability_expert"]) / 3
    assert np.allclose(kappa.to_numpy(), expected.to_numpy())


def test_validator_rejects_out_of_range() -> None:
    p = _panel()
    p.loc[0, "capability_benchmark"] = 1.5
    with pytest.raises(CapabilityValidationError):
        validate_capability_components(
            p["capability_benchmark"],
            p["capability_adoption"],
            p["capability_expert"],
        )


def test_validator_rejects_nan() -> None:
    p = _panel()
    p.loc[0, "capability_adoption"] = float("nan")
    with pytest.raises(CapabilityValidationError):
        validate_capability_components(
            p["capability_benchmark"],
            p["capability_adoption"],
            p["capability_expert"],
        )
