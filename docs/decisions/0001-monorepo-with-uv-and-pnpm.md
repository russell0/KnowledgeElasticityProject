# ADR 0001 — Monorepo with uv (Python) and pnpm (Node)

**Date.** 2026-04-29 · **Status.** Accepted

## Context

The project has Python services (analytics, API, ingestion), an R cross-
verification layer, a Next.js frontend, dbt models, and Terraform IaC.
Splitting into multiple repos imposes coordination tax for an 8-person
team and makes cross-cutting refactors expensive.

## Decision

Single monorepo. Python workspace managed by `uv` (fast, reproducible
lockfile, native virtualenv handling). Frontend workspace managed by
`pnpm` (efficient on disk, strict peer-dep enforcement, faster than npm).

## Consequences

- One `git clone` brings up everything; `make dev` is plausible.
- CI builds only the affected packages via path filters.
- Per-language tooling is unified at the root (`pyproject.toml`,
  `package.json`, `Makefile`).
- Deployment artifacts are still per-service Docker images.
