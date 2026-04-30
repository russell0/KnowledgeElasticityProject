"""Unit tests for structural-recovery math."""
from __future__ import annotations

import numpy as np
import pytest

from analytics.elasticity.structural import recover_elasticity, structural_denominator
from analytics.types import CalibrationConfig


def test_denominator_at_default_calibration() -> None:
    cal = CalibrationConfig(sigma_inv2_plus_lambda_e=1.0)
    assert structural_denominator(cal) == pytest.approx(-1.0)


def test_denominator_known_values() -> None:
    for c, expected in [
        (0.5, -0.5 * (1.0 + 1.0 / 0.5)),
        (1.0, -1.0),
        (2.0, -0.5 * (1.0 + 0.5)),
        (10.0, -0.5 * (1.0 + 0.1)),
    ]:
        cal = CalibrationConfig(sigma_inv2_plus_lambda_e=c)
        assert structural_denominator(cal) == pytest.approx(expected)


def test_recover_with_distribution() -> None:
    cal = CalibrationConfig(sigma_inv2_plus_lambda_e=1.0)
    rng = np.random.default_rng(0)
    beta_dist = rng.normal(-0.83, 0.10, 5000)
    eps_hat, lo, hi, _ = recover_elasticity(-0.83, calibration=cal, beta_distribution=beta_dist)
    assert eps_hat == pytest.approx(0.83)
    assert lo is not None and hi is not None
    assert lo < eps_hat < hi
