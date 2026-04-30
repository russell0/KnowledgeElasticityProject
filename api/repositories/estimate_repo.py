"""Estimate repository — reads mart_estimates from DuckDB."""
from __future__ import annotations

import duckdb

ESTIMATE_COLS = (
    "estimate_id", "domain_id", "specification_id", "beta_hat", "beta_se",
    "epsilon_hat", "epsilon_ci_lower", "epsilon_ci_upper",
    "n_observations", "n_clusters", "n_periods",
    "f_statistic", "placebo_pvalue",
    "input_data_hash", "input_data_version", "code_commit_sha",
    "config_hash", "mlflow_run_id", "container_digest",
    "estimated_at", "estimator_name", "notes", "data_provenance",
)


class EstimateRepository:
    def __init__(self, con: duckdb.DuckDBPyConnection) -> None:
        self.con = con

    def latest_per_domain(self) -> dict[str, dict]:
        rows = self.con.execute(
            f"""
            WITH ranked AS (
                SELECT *, ROW_NUMBER() OVER (
                    PARTITION BY domain_id, specification_id
                    ORDER BY estimated_at DESC
                ) AS rn
                FROM obs.mart_estimates
                WHERE specification_id = 'reduced_form_did_v1'
            )
            SELECT {",".join(ESTIMATE_COLS)} FROM ranked WHERE rn = 1
            """,
        ).fetchall()
        return {r[1]: dict(zip(ESTIMATE_COLS, r)) for r in rows}

    def get_by_id(self, estimate_id: str) -> dict | None:
        r = self.con.execute(
            f"SELECT {','.join(ESTIMATE_COLS)} FROM obs.mart_estimates WHERE estimate_id = ?",
            [estimate_id],
        ).fetchone()
        return dict(zip(ESTIMATE_COLS, r)) if r else None

    def list_for_domain(self, domain_id: str) -> list[dict]:
        rows = self.con.execute(
            f"""
            SELECT {",".join(ESTIMATE_COLS)}
            FROM obs.mart_estimates
            WHERE domain_id = ?
            ORDER BY estimated_at DESC
            """,
            [domain_id],
        ).fetchall()
        return [dict(zip(ESTIMATE_COLS, r)) for r in rows]
