"""Expert-assessment-component loader for the capability index.

In production this consumes results from the quarterly expert survey
(stood up in phase 4 per `docs/prompts/06_PHASE_4_DOMAIN_EXPANSION.md`).
For the local-dev demo it reads the synthetic component embedded in the
panel. Real surveys land in PostgreSQL `keo.expert_assessments` and a
quarterly Prefect flow recomputes the column.
"""
from __future__ import annotations

import pandas as pd


def expert_component(panel: pd.DataFrame) -> pd.Series:
    """Return the expert-assessment-component column from the panel."""
    if "capability_expert" not in panel.columns:
        msg = "panel missing capability_expert column."
        raise KeyError(msg)
    return panel["capability_expert"]
