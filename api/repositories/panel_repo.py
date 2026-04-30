"""Panel and rollout repository."""
from __future__ import annotations

import duckdb


class PanelRepository:
    def __init__(self, con: duckdb.DuckDBPyConnection) -> None:
        self.con = con

    def effort_series(self, domain_id: str) -> list[dict]:
        rows = self.con.execute(
            """
            SELECT month, effort_primary, effort_indexed, is_post_ai
            FROM obs.mart_monthly_panel
            WHERE domain_id = ?
            ORDER BY month
            """,
            [domain_id],
        ).fetchall()
        return [
            {"month": r[0], "effort_primary": float(r[1]), "effort_indexed": float(r[2]),
             "is_post_ai": bool(r[3])}
            for r in rows
        ]

    def capability_series(self, domain_id: str) -> list[dict]:
        rows = self.con.execute(
            """
            SELECT month, capability_index, capability_benchmark,
                   capability_adoption, capability_expert
            FROM obs.mart_monthly_panel
            WHERE domain_id = ?
            ORDER BY month
            """,
            [domain_id],
        ).fetchall()
        return [
            {"month": r[0], "capability_index": float(r[1]),
             "capability_benchmark": float(r[2]), "capability_adoption": float(r[3]),
             "capability_expert": float(r[4])}
            for r in rows
        ]

    def n_observations(self, domain_id: str) -> int:
        r = self.con.execute(
            "SELECT COUNT(*) FROM obs.mart_monthly_panel WHERE domain_id = ?",
            [domain_id],
        ).fetchone()
        return int(r[0]) if r else 0

    def ai_rollouts(self) -> list[dict]:
        rows = self.con.execute(
            "SELECT rollout_date, rollout_name FROM obs.dim_ai_rollouts ORDER BY rollout_date",
        ).fetchall()
        return [{"rollout_date": r[0], "rollout_name": r[1]} for r in rows]
