# ADR 0003 — DuckDB for analytics, PostgreSQL for panels

**Date.** 2026-04-29 · **Status.** Accepted

DuckDB handles sub-second analytical queries on 100M+ rows with no ops
overhead and integrates cleanly with dbt and pandas. PostgreSQL provides
relational guarantees for the published panel and the API. The two are
complementary; we don't try to make either do the other's job.
