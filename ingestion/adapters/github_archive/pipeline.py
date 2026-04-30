"""github_archive pipeline. Skeleton until phase implementation."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from .._skeleton import not_implemented_ingest


def ingest(
    start_date: date,
    end_date: date,
    *,
    output_root: Path,
    cost_limit_usd: float = 5.0,
    resume: bool = True,
    dry_run: bool = False,
):
    return not_implemented_ingest(
        "github_archive",
        start_date=start_date,
        end_date=end_date,
        output_root=output_root,
        cost_limit_usd=cost_limit_usd,
        resume=resume,
        dry_run=dry_run,
    )
