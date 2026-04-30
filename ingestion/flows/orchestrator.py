"""Top-level Prefect flow that fans out to per-source ingestion.

Real Prefect deployment lives in `infra/modules/compute/` once provisioned.
This module is the orchestration entrypoint; locally it's invokable
without a Prefect server.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

from ..adapters import (
    arxiv, courtlistener, github_archive, helm, openalex, pubmed, reddit,
    stack_exchange, wikipedia,
)


def ingest_all(
    start_date: date,
    end_date: date,
    *,
    output_root: Path,
    dry_run: bool = True,
) -> list[dict]:
    """Run all adapters in dry-run mode by default.

    The Stack Exchange adapter has a real fixture-based path; the others
    are skeletons that raise unless `dry_run=True`.
    """
    results: list[dict] = []

    # Stack Exchange — real fixture path.
    fixture = (
        Path("ingestion/adapters/stack_exchange/tests/fixtures/posts.sample.xml")
        .resolve()
    )
    if fixture.exists() and not dry_run:
        rep = stack_exchange.ingest(
            start_date, end_date, fixture_path=fixture, output_root=output_root,
        )
        results.append(rep.model_dump())

    # Other adapters — skeletons.
    for mod in (
        github_archive, wikipedia, openalex, arxiv, pubmed,
        courtlistener, reddit, helm,
    ):
        rep = mod.ingest(
            start_date, end_date, output_root=output_root, dry_run=dry_run,
        )
        results.append(rep.model_dump())
    return results
