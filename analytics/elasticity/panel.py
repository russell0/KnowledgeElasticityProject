"""Within-developer panel specification (§4.5, EXPLORATORY).

Requires individual-level effort data (Stack Overflow user histories,
GitHub user activity). Stubbed in v0.1; activated when those datasets are
ingested per phases 4–5.
"""
from __future__ import annotations

from typing import NoReturn


def estimate_within_developer_panel() -> NoReturn:
    msg = (
        "panel.estimate_within_developer_panel is stubbed. Individual-level "
        "data ingestion is a phase-4+ deliverable. See PRE_REGISTRATION.md §4.5."
    )
    raise NotImplementedError(msg)
