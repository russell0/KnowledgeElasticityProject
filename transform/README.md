# transform/ — dbt project

Layered architecture: `staging` → `intermediate` → `marts`. See
`docs/prompts/10_MODULE_DBT.md` for conventions.

## Run locally

```bash
cd transform
dbt deps              # install dbt_utils
dbt seed --target dev # load CSV seeds (domains, ai_rollouts, benchmark_releases)
dbt build --target dev
```

The `dev` target points at `../data/keo.duckdb` (configurable via
`KEO_DUCKDB_PATH`). The `test` target runs everything in-memory.

## Sources

The dbt project's source is the synthetic panel in DuckDB. In production,
the same models would consume real ingested data — only the source
declaration changes.

## Schema strategy

| Layer | Schema |
|-------|--------|
| Seeds | `seeds` |
| Staging | `staging` |
| Intermediate | `intermediate` |
| Marts | `analytics` |

This keeps dbt-built tables separate from the operational `keo` schema
that the API reads from. To make the API consume dbt's marts, point its
DuckDB queries at `analytics.fct_monthly_panel` (one-line change in
`api/repositories/panel_repo.py`).

## Lineage

```
synthetic_panel.mart_monthly_panel ─▶ stg_panel__monthly ─┬─▶ int_effort_indexed
                                                          ├─▶ int_capability_components
                                                          │      └─▶ int_capability_index
                                                          └────────────────────────┐
                                                                                    ▼
                                                                       fct_monthly_panel
seeds.domains   ───────────▶  dim_domain
seeds.ai_rollouts ────────▶  dim_ai_rollouts
```
