"""API test fixtures.

Each test gets a fresh DuckDB seeded with synthetic data, plus a real
TestClient against the FastAPI app pointed at that DB.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import duckdb
import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def seeded_duckdb(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("api_synth")
    parquet_dir = out / "parquet"
    db = out / "keo.duckdb"
    subprocess.check_call(
        [sys.executable, "scripts/generate_synthetic_data.py", "--out", str(parquet_dir)],
        cwd=REPO_ROOT,
    )
    subprocess.check_call(
        [sys.executable, "scripts/load_panel_into_duckdb.py", "--in", str(parquet_dir),
         "--db", str(db)],
        cwd=REPO_ROOT,
    )
    # Seed at least one estimate row so /estimates routes return something.
    con = duckdb.connect(str(db))
    con.execute(
        """
        INSERT OR REPLACE INTO obs.mart_estimates VALUES (
            'keo-swe-v10-test1','swe','reduced_form_did_v1',
            -0.85, 0.05,
            0.85, 0.65, 1.05,
            100, 1, 100, NULL, NULL,
            'datahash','v0.1','sha','confhash','mlrun','digest',
            CURRENT_TIMESTAMP, 'reduced_form_did_v1', '', NULL, 'synthetic'
        );
        """,
    )
    con.close()
    return db


@pytest.fixture()
def api_client(seeded_duckdb: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("KEO_DUCKDB_PATH", str(seeded_duckdb))
    monkeypatch.setenv("KEO_ENV", "dev")
    # Important: import after env is set so Settings reads the right DB path.
    from api.deps.db import close_duckdb
    close_duckdb()
    from api.main import create_app
    app = create_app()
    with TestClient(app) as client:
        yield client
    close_duckdb()
