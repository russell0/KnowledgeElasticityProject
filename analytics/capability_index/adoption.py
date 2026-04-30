"""Adoption-component loader for the capability index."""
from __future__ import annotations

import pandas as pd


def adoption_component(panel: pd.DataFrame) -> pd.Series:
    """Return the adoption-component column from the panel."""
    if "capability_adoption" not in panel.columns:
        msg = "panel missing capability_adoption column."
        raise KeyError(msg)
    return panel["capability_adoption"]
