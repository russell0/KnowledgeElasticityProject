from __future__ import annotations

from datetime import date
from pathlib import Path

from ingestion.flows.orchestrator import ingest_all


def test_dry_run_all_adapters_returns_reports(tmp_path: Path) -> None:
    out = ingest_all(date(2018, 1, 1), date(2018, 1, 31),
                     output_root=tmp_path, dry_run=True)
    assert len(out) >= 8  # at least the eight skeleton adapters
    assert all("source" in r for r in out)
