"""Pipeline integration tests against the fixture."""
from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from ingestion.adapters.stack_exchange.checkpoint import InMemoryCheckpoint
from ingestion.adapters.stack_exchange.pipeline import (
    CostBudgetExceeded,
    ingest,
)

FIXTURE = (
    Path(__file__).parent.parent / "tests" / "fixtures" / "posts.sample.xml"
).resolve()


def test_pipeline_runs_end_to_end(tmp_path: Path) -> None:
    cp = InMemoryCheckpoint()
    rep = ingest(
        date(2018, 1, 1),
        date(2018, 12, 31),
        fixture_path=FIXTURE,
        output_root=tmp_path,
        checkpoint=cp,
    )
    assert rep.records_ingested == 4  # one record falls outside the window (2017-12-31)
    assert rep.quarantined_records == 1
    assert Path(rep.output_path).exists()


def test_pipeline_is_idempotent(tmp_path: Path) -> None:
    cp = InMemoryCheckpoint()
    r1 = ingest(date(2018, 1, 1), date(2018, 12, 31),
                fixture_path=FIXTURE, output_root=tmp_path, checkpoint=cp)
    r2 = ingest(date(2018, 1, 1), date(2018, 12, 31),
                fixture_path=FIXTURE, output_root=tmp_path, checkpoint=cp)
    # Second run respects the checkpoint and reports zero new records.
    assert r1.records_ingested >= 1
    assert r2.records_ingested == 0


def test_dry_run_returns_estimate(tmp_path: Path) -> None:
    rep = ingest(
        date(2018, 1, 1), date(2018, 12, 31),
        fixture_path=FIXTURE, output_root=tmp_path, dry_run=True,
    )
    assert rep.records_ingested == 0


def test_cost_budget_enforced(tmp_path: Path) -> None:
    with pytest.raises(CostBudgetExceeded):
        ingest(
            date(2018, 1, 1), date(2018, 12, 31),
            fixture_path=FIXTURE, output_root=tmp_path,
            cost_limit_usd=0.0,
        )
