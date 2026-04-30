"""DuckDB connection management for the API.

For the local-dev demo the API reads directly from DuckDB. For production
the same repositories are pluggable into asyncpg-backed PostgreSQL.
"""
from __future__ import annotations

import threading
from typing import Optional

import duckdb

from ..config import Settings

_lock = threading.Lock()
_con: Optional[duckdb.DuckDBPyConnection] = None


def get_duckdb(settings: Settings | None = None) -> duckdb.DuckDBPyConnection:
    """Return a process-wide DuckDB connection (read-only)."""
    global _con
    if _con is not None:
        return _con
    with _lock:
        if _con is not None:
            return _con
        s = settings or Settings()
        if not s.duckdb_path.exists():
            msg = (
                f"DuckDB file not found at {s.duckdb_path}. "
                f"Run `make seed` to generate the synthetic panel."
            )
            raise FileNotFoundError(msg)
        _con = duckdb.connect(str(s.duckdb_path), read_only=True)
        return _con


def close_duckdb() -> None:
    global _con
    if _con is not None:
        _con.close()
        _con = None
