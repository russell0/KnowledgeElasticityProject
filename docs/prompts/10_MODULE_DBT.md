# PROMPT 10 — Module Spec: dbt Models

## When to use this prompt

When adding or modifying dbt models in `transform/`. Encodes the conventions that keep our data layer maintainable and our results reproducible.

## Pre-flight

Read `00_CLAUDE.md`. Read `transform/dbt_project.yml` and `transform/README.md`. Review existing models in the layer you're modifying.

## Layered architecture

```
sources (raw, immutable, from ingestion)
   ↓
staging (1:1 with sources, type-cast, renamed, light cleanup)
   ↓
intermediate (joins, dedup, derivations, business logic)
   ↓
marts (final tables consumed by analytics and API)
```

- **Staging models** are simple SELECTs with type casts and column renames. No joins. No aggregations. One staging model per source entity.
- **Intermediate models** are where business logic lives. Joins happen here. Derivations happen here. Multi-step pipelines are broken into multiple intermediate models for readability.
- **Marts** are stable. They are versioned. They are documented. Downstream consumers (analytics, API, dashboard) bind to mart names, so renaming a mart is a breaking change.

## Naming conventions

| Layer | Prefix | Example |
|-------|--------|---------|
| Staging | `stg_<source>__<entity>` | `stg_stack_exchange__posts` |
| Intermediate | `int_<topic>_<verb>` | `int_swe_effort_indexed` |
| Marts (dimensions) | `dim_<noun>` | `dim_domain` |
| Marts (facts) | `fct_<noun>` | `fct_monthly_panel` |
| Analytics outputs | `mart_<topic>_<noun>` | `mart_estimates` |

## File structure

```
transform/
├── dbt_project.yml
├── profiles.yml.example
├── packages.yml
├── models/
│   ├── staging/
│   │   └── <source>/
│   │       ├── _<source>__sources.yml    # source declaration
│   │       ├── _<source>__models.yml     # model docs and tests
│   │       └── stg_<source>__<entity>.sql
│   ├── intermediate/
│   │   ├── <topic>/
│   │   │   ├── _<topic>__models.yml
│   │   │   └── int_<topic>_<verb>.sql
│   │   └── ...
│   └── marts/
│       ├── core/
│       │   ├── _core__models.yml
│       │   ├── dim_domain.sql
│       │   ├── fct_monthly_panel.sql
│       │   └── ...
│       └── analytics/
│           ├── _analytics__models.yml
│           ├── mart_estimates.sql
│           └── ...
├── seeds/
│   ├── domains.csv
│   ├── ai_rollouts.csv
│   ├── benchmark_releases.csv
│   └── ...
├── macros/
│   ├── normalize_to_baseline.sql
│   ├── domain_filter.sql
│   └── ...
├── tests/
│   ├── generic/
│   │   ├── test_monotonic.sql
│   │   └── test_no_future_dates.sql
│   └── singular/
│       └── assert_panel_has_no_gaps.sql
└── analyses/
    └── (ad-hoc queries, not built into the DAG)
```

## SQL style

- Lowercase keywords: `select`, not `SELECT`.
- Trailing commas in select lists.
- Indent CTEs:

```sql
with
    posts as (
        select * from {{ ref('stg_stack_exchange__posts') }}
    ),
    monthly_aggregate as (
        select
            domain_id,
            date_trunc('month', created_at) as month,
            count(*) as post_count
        from posts
        group by 1, 2
    )
select * from monthly_aggregate
```

- Prefer CTEs over subqueries.
- Prefer explicit column lists over `select *` in marts. (Staging may use `select *` since the underlying schema is canonical.)
- One CTE per logical step. Name them descriptively.
- Window functions over self-joins where equivalent.

## Tests (mandatory on every model)

### Generic tests on every column in marts

- `not_null` where applicable.
- `unique` on primary keys.
- `accepted_values` on enums.
- `relationships` on foreign keys.
- Custom: `test_monotonic` on time-ordered values, `test_no_future_dates` on dates.

### Source freshness expectations

Every source in `_<source>__sources.yml` declares freshness:

```yaml
freshness:
  warn_after: { count: 7, period: day }
  error_after: { count: 30, period: day }
loaded_at_field: ingested_at
```

`dbt source freshness` runs nightly. Failures alert via the standard pipeline-health Grafana dashboard.

### Singular tests for invariants

In `tests/singular/`, write tests for invariants that don't fit the generic test pattern:

- `assert_panel_has_no_gaps.sql` — every domain has a row for every month in the date spine.
- `assert_capability_index_in_range.sql` — every value of κ is in [0, 1].
- `assert_baseline_period_indexed_correctly.sql` — values in the baseline period average to ~100 after indexing.

These tests fail loudly. They are not warnings.

## Documentation (mandatory)

Every model has a description in its `_models.yml` block:

```yaml
- name: int_swe_effort_indexed
  description: |
    Software-engineering effort proxy indexed to the pre-AI baseline period
    (January 2022 = 100). Combines Stack Overflow Q&A volume and GitHub commit
    counts using the weighting scheme documented in METHODOLOGY.md §3.4.

    Refresh: monthly, after the GitHub Archive ingester completes.
    Latency: 7 days behind real-time at month boundaries.
  columns:
    - name: month
      description: First day of the month (UTC).
      tests: [not_null]
    - name: effort_indexed
      description: |
        Effort proxy indexed to baseline period. Mean is approximately 100 in the
        baseline range; deviations represent percentage-point changes from baseline.
      tests:
        - not_null
        - dbt_utils.accepted_range:
            min_value: 0
            max_value: 1000
```

Descriptions must be specific. "This model contains data" is not a description.

## Data refresh strategy

dbt runs are scheduled in Prefect:
- Staging models: daily, after ingestion.
- Intermediate models: daily, after staging.
- Marts: daily.
- Analytics marts: weekly OR triggered by new estimate runs.

`dbt build` runs both `run` and `test` and stops on the first test failure. Production deploys never run `dbt run` without `dbt test`.

## Materialization strategy

- Staging: `view` (cheap to recompute, schema changes propagate).
- Intermediate: `table` (compute once, query many times).
- Marts: `table` with `incremental` for high-volume tables (e.g., the GitHub events panel).

Incremental models declare:
- `unique_key`: the primary key.
- `incremental_strategy`: `merge` for slowly-changing data, `append` for append-only.
- `on_schema_change`: `fail` (we never want silent schema drift).

## Performance

Marts are queried by the API and dashboard. Latency matters. Optimize:
- Pre-aggregate at the granularity consumers actually need.
- Add indexes/clustering keys on commonly-filtered columns (especially `domain_id`, `month`).
- Verify query plans for the API's hot paths.

If a mart query takes > 200ms in production, it's a bug. Either pre-aggregate further or add an index.

## Lineage hygiene

`dbt docs generate` produces a lineage graph. The graph must:
- Be acyclic (dbt enforces this).
- Have no orphan models.
- Have clear layered structure (no staging models referring to marts).

`dbt run-operation graph_check` runs in CI on every PR.

## Hand-off

When adding or modifying a model:
1. Open a PR.
2. Run `dbt build` locally; all tests pass.
3. Verify `dbt docs generate` produces clean documentation.
4. If the change touches a mart, get review from someone who consumes the mart.
5. If the change is breaking, file an amendment to the API contract and notify all consumers.

Merge only after all checks pass.
