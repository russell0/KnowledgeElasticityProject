"""Benchmark-component loader for the capability index.

In the production pipeline this would consume the HELM ingestion adapter
output. For the local-dev demo it reads precomputed values from the panel.
"""
from __future__ import annotations

import pandas as pd


def benchmark_component(panel: pd.DataFrame) -> pd.Series:
    """Return the benchmark-component column from the panel."""
    if "capability_benchmark" not in panel.columns:
        msg = "panel missing capability_benchmark column."
        raise KeyError(msg)
    return panel["capability_benchmark"]
