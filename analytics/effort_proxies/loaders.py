"""Load effort panels from DuckDB or PostgreSQL.

The public function is `load_effort_panel`. It returns a DataFrame indexed
by month with effort_primary, effort_indexed, secondary proxies, and the
capability index components.
"""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from ..types import DomainId
from .validators import validate_effort_panel


def _default_db_path() -> Path:
    return Path("data/keo.duckdb")


def load_effort_panel(
    domain_id: DomainId,
    *,
    db_path: Path | None = None,
    use_secondary_proxy: str | None = None,
) -> pd.DataFrame:
    """Return a validated monthly panel for one domain.

    Parameters
    ----------
    domain_id : DomainId
        One of the eight pre-registered IDs.
    db_path : Path, optional
        DuckDB file produced by `scripts/load_panel_into_duckdb.py`.
        Defaults to `data/keo.duckdb`.
    use_secondary_proxy : 'a' | 'b' | None
        If set, replaces effort_primary with the corresponding secondary
        proxy (used for robustness check #2 of pre-registration §5).
    """
    db_path = db_path or _default_db_path()
    if not db_path.exists():
        msg = (
            f"DuckDB file {db_path} not found. "
            f"Run: python scripts/generate_synthetic_data.py && "
            f"python scripts/load_panel_into_duckdb.py"
        )
        raise FileNotFoundError(msg)

    con = duckdb.connect(str(db_path), read_only=True)
    cols = (
        "domain_id", "month", "effort_primary", "effort_indexed",
        "effort_secondary_a", "effort_secondary_b",
        "capability_index", "capability_benchmark", "capability_adoption",
        "capability_expert", "is_post_ai",
    )
    rows = con.execute(
        f"""
        SELECT {','.join(cols)}
        FROM obs.mart_monthly_panel
        WHERE domain_id = ?
        ORDER BY month
        """,
        [domain_id],
    ).fetchall()
    con.close()
    df = pd.DataFrame(rows, columns=cols)

    if use_secondary_proxy == "a":
        df["effort_primary"] = df["effort_secondary_a"]
    elif use_secondary_proxy == "b":
        df["effort_primary"] = df["effort_secondary_b"]
    elif use_secondary_proxy is not None:
        msg = f"use_secondary_proxy must be one of None|'a'|'b', got {use_secondary_proxy!r}"
        raise ValueError(msg)

    df["month"] = pd.to_datetime(df["month"])
    validate_effort_panel(df)
    return df
