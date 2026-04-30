"""Shared skeleton for adapters not yet implemented in v0.1.

Each adapter under `ingestion/adapters/<source>/` re-exports `ingest` from
this module until phase 1+ implements its real flow. The contract matches
`docs/prompts/09_MODULE_INGESTION_ADAPTER.md` so downstream code can be
written before the adapter ships.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from typing import NoReturn

from .stack_exchange.schemas import IngestionReport


def not_implemented_ingest(
    source_name: str,
    *,
    start_date: date,
    end_date: date,
    output_root: Path,  # noqa: ARG001 — kept for parity with real adapters
    cost_limit_usd: float = 5.0,  # noqa: ARG001
    resume: bool = True,  # noqa: ARG001
    dry_run: bool = False,
) -> IngestionReport:
    if dry_run:
        return IngestionReport(
            source=source_name, entity="all", records_ingested=0, bytes_archived=0,
            cost_usd=0.0, output_path="(not implemented)",
            started_at=datetime.now(tz=timezone.utc),
            finished_at=datetime.now(tz=timezone.utc),
        )
    msg = (
        f"Adapter `{source_name}` is a v0.1 skeleton. The full implementation lands in "
        f"phase {{1: 'github_archive', 3: 'arxiv', 4: 'wikipedia openalex reddit', "
        f"5: 'pubmed courtlistener helm'}} per docs/prompts/."
    )
    raise NotImplementedError(msg)
