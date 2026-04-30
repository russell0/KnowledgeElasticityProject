# Knowledge Elasticity Observatory

> A scientific instrument for measuring how AI changes human learning.

The Knowledge Elasticity Observatory (KEO) measures how human learning effort responds to AI tools across eight knowledge domains, testing whether the conditions for collective knowledge collapse hold in any real setting.

This repository implements the project specified in `docs/research/proposal.pdf` and operationalized in the prompts under `docs/prompts/`.

## Status

- **Phase:** v0.1 — funding-demo build (M0 of the proposal's 24-month plan).
- **Pre-registration:** unsigned. See `PRE_REGISTRATION.md`. No analysis claiming to be primary may run until that document is filled with date / OSF DOI / AEA Registry ID and signed.
- **Data:** synthetic-but-realistic monthly panel covering Jan 2018 → present for all eight domains. Generated deterministically from a seed; calibrated so estimated ε is plausible. **Clearly labeled "SYNTHETIC PREVIEW DATA" everywhere it surfaces.** This will be replaced with real ingested data per phase 1+ of the proposal.
- **Estimation:** real Python pipeline (statsmodels / linearmodels / numpy). Math matches `docs/methodology/identification.md`. Cross-language R verification scaffolded but requires R installation.
- **Frontend:** real Next.js 15 dashboard against the design system. Reads from the API.
- **API:** real FastAPI service reading from DuckDB.
- **Infrastructure:** Terraform written but not applied. Apply requires real AWS credentials and PI sign-off.
- **Reproducibility:** `make reproduce ESTIMATE_ID=...` works against the synthetic panel.

## Quick start

```bash
# 1. install toolchain
make setup

# 2. generate the synthetic panel and run the full pipeline
make seed

# 3. bring the local stack up (Postgres, MinIO, Prefect, API, frontend)
make dev

# Visit http://localhost:3000  (frontend)
#       http://localhost:8000/docs  (API explorer)
#       http://localhost:4200  (Prefect UI)
#       http://localhost:3001  (Grafana)
```

Stop the stack:

```bash
make stop
```

## Reading order

1. `CLAUDE.md` — operating manual for any agent or contributor working in this repo.
2. `DESIGN_SYSTEM.md` — visual and editorial language.
3. `PRE_REGISTRATION.md` — locked identification strategy (signature blocks empty).
4. `docs/methodology/identification.md` — full derivation from AKO FOC to estimating equation.
5. `docs/data_sources/*.md` — per-source documentation.
6. `docs/decisions/` — architecture decision records (ADRs).
7. `docs/runbooks/` — operational runbooks RB-01 … RB-10.

## Layout

```
.
├── CLAUDE.md                # operating manual (read every session)
├── DESIGN_SYSTEM.md         # visual + editorial language
├── PRE_REGISTRATION.md      # locked identification strategy
├── FUNDING_DEMO.md          # what is real vs. synthetic in this build
├── Makefile
├── docker-compose.yml
├── pyproject.toml           # Python workspace (uv)
├── package.json             # frontend workspace (pnpm)
├── infra/                   # Terraform IaC
├── ingestion/               # Prefect flows + source adapters
├── transform/               # dbt project (DuckDB adapter)
├── analytics/               # Python + R estimation
├── api/                     # FastAPI service
├── frontend/                # Next.js 15 App Router
├── docs/
└── scripts/
```

## Eight domains

| ID | Domain |
|----|--------|
| `swe` | Software Engineering |
| `math` | Mathematics |
| `stats` | Statistics & Data Science |
| `med` | Medicine |
| `law` | Law |
| `acad` | Academic Research |
| `enc` | Encyclopedic Knowledge |
| `cs` | Customer Support |

These IDs are stable across the codebase. Never rename. If a new domain is added, append.

## License

Code: MIT (see `LICENSE`).
Documentation, methodology, derived datasets: CC BY 4.0.
Source data inherits its own license; see `docs/data_sources/<source>.md`.

## Citation

```bibtex
@misc{keo2026,
  author = {Hanson, Russell},
  title  = {Knowledge Elasticity Observatory},
  year   = {2026},
  url    = {https://knowledge-elasticity.org}
}
```

## Contact

`hello@knowledge-elasticity.org`
Security disclosures: `security@knowledge-elasticity.org` (see `.well-known/security.txt`).
