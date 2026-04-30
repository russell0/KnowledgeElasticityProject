"""Load the synthetic Parquet panel into a local DuckDB file.

The DuckDB file is what the API and dbt point at for the local-dev demo.
For production, panels live in PostgreSQL.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb


def load(in_dir: Path, db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    con.execute("CREATE SCHEMA IF NOT EXISTS obs;")

    # Load tables. Use CREATE OR REPLACE to make the loader idempotent.
    con.execute(f"""
        CREATE OR REPLACE TABLE obs.mart_monthly_panel AS
        SELECT
            domain_id,
            CAST(month AS DATE) AS month,
            effort_primary,
            effort_indexed,
            effort_secondary_a,
            effort_secondary_b,
            capability_index,
            capability_benchmark,
            capability_adoption,
            capability_expert,
            is_post_ai
        FROM read_parquet('{in_dir.resolve()}/panel.parquet');
    """)

    con.execute(f"""
        CREATE OR REPLACE TABLE obs.dim_ai_rollouts AS
        SELECT
            CAST(rollout_date AS DATE) AS rollout_date,
            rollout_name
        FROM read_parquet('{in_dir.resolve()}/ai_rollouts.parquet');
    """)

    con.execute(f"""
        CREATE OR REPLACE TABLE obs.dim_domain AS
        SELECT
            domain_id,
            target_epsilon,
            sort_order,
            CASE domain_id
                WHEN 'swe'   THEN 'Software Engineering'
                WHEN 'math'  THEN 'Mathematics'
                WHEN 'stats' THEN 'Statistics & Data Science'
                WHEN 'med'   THEN 'Medicine'
                WHEN 'law'   THEN 'Law'
                WHEN 'acad'  THEN 'Academic Research'
                WHEN 'enc'   THEN 'Encyclopedic Knowledge'
                WHEN 'cs'    THEN 'Customer Support'
            END AS name,
            CASE domain_id
                WHEN 'swe'   THEN 'Stack Overflow Q&A volume'
                WHEN 'math'  THEN 'Math.SE posts; arXiv math'
                WHEN 'stats' THEN 'CrossValidated posts'
                WHEN 'med'   THEN 'PubMed publication rate'
                WHEN 'law'   THEN 'CourtListener opinions'
                WHEN 'acad'  THEN 'OpenAlex publications'
                WHEN 'enc'   THEN 'Wikipedia editor counts'
                WHEN 'cs'    THEN 'Reddit subreddit activity'
            END AS primary_effort_proxy,
            CASE domain_id
                WHEN 'swe'   THEN 'HumanEval, SWE-bench'
                WHEN 'math'  THEN 'MATH, AIME'
                WHEN 'stats' THEN 'DSEval, MMLU stats'
                WHEN 'med'   THEN 'MedQA, MultiMedQA'
                WHEN 'law'   THEN 'LegalBench, Bar Exam'
                WHEN 'acad'  THEN 'HELM, GPQA'
                WHEN 'enc'   THEN 'MMLU, TriviaQA'
                WHEN 'cs'    THEN 'Custom CX benchmarks'
            END AS capability_anchor
        FROM read_parquet('{in_dir.resolve()}/domains.parquet');
    """)

    # Empty estimates table (populated by run_estimate.py).
    con.execute("""
        CREATE TABLE IF NOT EXISTS obs.mart_estimates (
            estimate_id TEXT PRIMARY KEY,
            domain_id TEXT NOT NULL,
            specification_id TEXT NOT NULL,
            beta_hat DOUBLE NOT NULL,
            beta_se DOUBLE NOT NULL,
            epsilon_hat DOUBLE NOT NULL,
            epsilon_ci_lower DOUBLE NOT NULL,
            epsilon_ci_upper DOUBLE NOT NULL,
            n_observations INTEGER NOT NULL,
            n_clusters INTEGER NOT NULL,
            n_periods INTEGER NOT NULL,
            f_statistic DOUBLE,
            placebo_pvalue DOUBLE,
            input_data_hash TEXT NOT NULL,
            input_data_version TEXT NOT NULL,
            code_commit_sha TEXT NOT NULL,
            config_hash TEXT NOT NULL,
            mlflow_run_id TEXT NOT NULL,
            container_digest TEXT NOT NULL,
            estimated_at TIMESTAMP NOT NULL,
            estimator_name TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            bootstrap_distribution_path TEXT,
            data_provenance TEXT NOT NULL DEFAULT 'synthetic'
        );
    """)

    n_panel = con.execute("SELECT COUNT(*) FROM obs.mart_monthly_panel").fetchone()
    n_dom = con.execute("SELECT COUNT(*) FROM obs.dim_domain").fetchone()
    n_roll = con.execute("SELECT COUNT(*) FROM obs.dim_ai_rollouts").fetchone()

    print(f"Loaded {n_panel[0]} panel rows, {n_dom[0]} domains, {n_roll[0]} rollouts.")
    con.close()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="in_dir", type=Path, default=Path("data/synthetic"))
    p.add_argument("--db", type=Path, default=Path("data/obs.duckdb"))
    args = p.parse_args()
    load(args.in_dir, args.db)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
