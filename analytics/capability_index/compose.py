"""Compose the AI capability index κ from its three components.

κ = mean(benchmark, adoption, expert), bounded to [0, 1] per
pre-registration §3.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .adoption import adoption_component
from .benchmarks import benchmark_component
from .experts import expert_component
from .validators import validate_capability_components


def compose_capability(panel: pd.DataFrame) -> pd.Series:
    b = benchmark_component(panel)
    a = adoption_component(panel)
    e = expert_component(panel)
    validate_capability_components(b, a, e)
    kappa = (b.to_numpy() + a.to_numpy() + e.to_numpy()) / 3.0
    return pd.Series(np.clip(kappa, 0.0, 1.0), index=panel.index, name="capability_index")
