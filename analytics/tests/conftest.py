"""Shared pytest fixtures."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def synthetic_db(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Generate the synthetic panel into a tmp DuckDB once per session."""
    out = tmp_path_factory.mktemp("synth")
    parquet_dir = out / "parquet"
    db_path = out / "keo.duckdb"
    subprocess.check_call(
        [sys.executable, "scripts/generate_synthetic_data.py", "--out", str(parquet_dir)],
        cwd=REPO_ROOT,
    )
    subprocess.check_call(
        [
            sys.executable,
            "scripts/load_panel_into_duckdb.py",
            "--in",
            str(parquet_dir),
            "--db",
            str(db_path),
        ],
        cwd=REPO_ROOT,
    )
    return db_path
