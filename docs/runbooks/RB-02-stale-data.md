# RB-02 — Dashboard shows stale data

**Symptoms.** "Last updated" timestamp > 24h. Estimates haven't refreshed.

Check Prefect (latest estimate flow), ingestion freshness, dbt run logs.

If ingestion failed → RB-04.
If dbt failed → check failing model logs.
If estimation failed → re-run via `make estimate-rerun ESTIMATE_ID=...`.
