"""Domain repository — reads from DuckDB."""
from __future__ import annotations

from typing import Iterable

import duckdb


class DomainRepository:
    def __init__(self, con: duckdb.DuckDBPyConnection) -> None:
        self.con = con

    def list_all(self) -> list[dict]:
        rows = self.con.execute(
            """
            SELECT domain_id, name, primary_effort_proxy, capability_anchor, sort_order
            FROM obs.dim_domain
            ORDER BY sort_order
            """,
        ).fetchall()
        cols = ("domain_id", "name", "primary_effort_proxy", "capability_anchor", "sort_order")
        return [dict(zip(cols, r)) for r in rows]

    def get(self, domain_id: str) -> dict | None:
        row = self.con.execute(
            """
            SELECT domain_id, name, primary_effort_proxy, capability_anchor, sort_order
            FROM obs.dim_domain
            WHERE domain_id = ?
            """,
            [domain_id],
        ).fetchone()
        if row is None:
            return None
        cols = ("domain_id", "name", "primary_effort_proxy", "capability_anchor", "sort_order")
        return dict(zip(cols, row))

    def get_descriptions(self) -> dict[str, str]:
        return {
            "swe": (
                "Software-engineering effort, measured by Stack Overflow Q&A volume "
                "and GitHub commit aggregates. AI capability anchored to HumanEval and "
                "SWE-bench."
            ),
            "math": (
                "Mathematics effort, measured by Math.SE post volumes and arXiv math "
                "submissions. AI capability anchored to MATH and AIME."
            ),
            "stats": (
                "Statistics and data science, measured via CrossValidated and Kaggle "
                "kernel publications. AI capability anchored to DSEval and MMLU stats."
            ),
            "med": (
                "Medicine and biomedical research, measured by PubMed publication rates. "
                "AI capability anchored to MedQA and MultiMedQA."
            ),
            "law": (
                "Legal opinion production from CourtListener; capability anchored to "
                "LegalBench and Bar-Exam performance of frontier models."
            ),
            "acad": (
                "Academic research across disciplines, measured via OpenAlex publication "
                "and citation counts. Capability anchored to HELM and GPQA."
            ),
            "enc": (
                "Encyclopedic editing, measured via Wikipedia editor counts. Capability "
                "anchored to MMLU and TriviaQA."
            ),
            "cs": (
                "Customer support knowledge in product communities, measured via Reddit "
                "subreddit activity. Capability via custom CX benchmarks."
            ),
        }
