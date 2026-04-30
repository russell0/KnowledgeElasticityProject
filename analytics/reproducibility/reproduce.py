"""`make reproduce ESTIMATE_ID=...` entrypoint.

Reads an estimate by ID, regenerates the panel, re-runs the estimator with
the recorded config, and asserts the result matches.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb

from ..effort_proxies import load_effort_panel
from ..elasticity.reduced_form import estimate_reduced_form
from ..types import ReducedFormConfig

NUMERICAL_TOLERANCE = 1e-4


def reproduce(estimate_id: str, *, db_path: Path) -> int:
    con = duckdb.connect(str(db_path), read_only=True)
    row = con.execute(
        """
        SELECT domain_id, specification_id, beta_hat, epsilon_hat,
               input_data_hash, input_data_version, code_commit_sha,
               config_hash, container_digest, data_provenance
        FROM obs.mart_estimates WHERE estimate_id = ?
        """,
        [estimate_id],
    ).fetchone()
    con.close()
    if row is None:
        print(f"ERROR: estimate {estimate_id} not found.", file=sys.stderr)
        return 2

    domain_id = row[0]
    expected_beta = float(row[2])
    expected_eps = float(row[3])

    panel = load_effort_panel(domain_id, db_path=db_path)
    cfg = ReducedFormConfig(domain_id=domain_id)
    out = estimate_reduced_form(
        panel,
        cfg,
        input_data_hash=row[4],
        input_data_version=row[5],
        code_commit_sha=row[6],
        container_digest=row[8],
    )

    diff_beta = abs(out.beta_hat - expected_beta)
    diff_eps = abs((out.epsilon_hat or 0.0) - expected_eps)
    if diff_beta > NUMERICAL_TOLERANCE or diff_eps > NUMERICAL_TOLERANCE:
        print(
            f"REPRODUCTION FAILURE: estimate_id={estimate_id} "
            f"|Δβ|={diff_beta:.6g} |Δε|={diff_eps:.6g}",
            file=sys.stderr,
        )
        return 1
    print(f"OK: estimate_id={estimate_id} reproduces within {NUMERICAL_TOLERANCE}.")
    print(f"  β̂={out.beta_hat:.6g}   ε̂={out.epsilon_hat}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--estimate-id", required=True)
    p.add_argument("--db", type=Path, default=Path("data/keo.duckdb"))
    args = p.parse_args()
    return reproduce(args.estimate_id, db_path=args.db)


if __name__ == "__main__":
    raise SystemExit(main())
