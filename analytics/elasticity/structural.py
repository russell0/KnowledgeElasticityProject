"""Structural recovery of ε from the reduced-form coefficient β.

From the AKO first-order condition, MB(e) = MC(e) gives

    log(MB) ≈ log(MC) = (α − 1) · log(e),  ⇒  log(e) = ε · log(MB) + const.

The capability index κ enters MB through the precision g(σ⁻² + λ_I·e + τ_A)
with τ_A linear in κ. Differentiating gives

    ∂log(MB)/∂κ = -½ · (1 + 1 / (σ⁻² + λ_I·e + τ_A)).

Evaluated at the calibration baseline (default σ⁻² + λ_I·e = 1, τ_A = 0)
this is exactly −1.  We therefore recover ε̂ = β̂ / (∂log(MB)/∂κ) = -β̂.

The full derivation lives in `docs/methodology/identification.md` §4.
"""
from __future__ import annotations

import numpy as np

from ..types import CalibrationConfig


def structural_denominator(calibration: CalibrationConfig, *, tau_a: float = 0.0) -> float:
    """Return ∂log(MB)/∂κ evaluated at the calibration baseline."""
    total = calibration.sigma_inv2_plus_lambda_e + tau_a
    if total <= 0:
        msg = f"calibration σ⁻²+λe+τ_A must be positive; got {total}"
        raise ValueError(msg)
    return -0.5 * (1.0 + 1.0 / total)


def recover_elasticity(
    beta_hat: float,
    *,
    calibration: CalibrationConfig,
    beta_distribution: np.ndarray | None = None,
    ci_alpha: float = 0.05,
) -> tuple[float, float | None, float | None, np.ndarray | None]:
    """Recover ε̂ and CI from β̂ and (optional) bootstrap distribution.

    Returns (epsilon_hat, ci_lower, ci_upper, epsilon_bootstrap_dist).
    """
    denom = structural_denominator(calibration)
    eps_hat = beta_hat / denom

    if beta_distribution is None or len(beta_distribution) == 0:
        return eps_hat, None, None, None

    eps_dist = beta_distribution / denom
    lo = float(np.quantile(eps_dist, ci_alpha / 2.0))
    hi = float(np.quantile(eps_dist, 1.0 - ci_alpha / 2.0))
    # Distribution may be inverted depending on sign of denom; keep order.
    if lo > hi:
        lo, hi = hi, lo
    return eps_hat, lo, hi, eps_dist
