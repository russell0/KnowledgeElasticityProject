"""Validators for capability-index components."""
from __future__ import annotations

import pandas as pd


class CapabilityValidationError(ValueError):
    """Raised when a capability component is invalid."""


def validate_capability_components(b: pd.Series, a: pd.Series, e: pd.Series) -> None:
    for name, s in (("benchmark", b), ("adoption", a), ("expert", e)):
        if s.isna().any():
            raise CapabilityValidationError(f"{name} component contains NaN.")
        if not ((s >= 0) & (s <= 1)).all():
            raise CapabilityValidationError(f"{name} component outside [0, 1].")
        if len(s) == 0:
            raise CapabilityValidationError(f"{name} component is empty.")
    if not (len(b) == len(a) == len(e)):
        raise CapabilityValidationError("Component lengths differ.")
