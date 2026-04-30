# ADR 0002 — Monolith-first; no microservices

**Date.** 2026-04-29 · **Status.** Accepted

## Context

KEO has light traffic, low write volume, and a small team. Microservices
would impose distributed-systems tax (network failures, eventual
consistency, multi-service deploys, observability complexity) without
benefit at this scale.

## Decision

A few well-scoped services in one monorepo:

- **API service** (`api/`) — read-only public REST.
- **Ingestion** (`ingestion/`) — Prefect flows.
- **Analytics** (`analytics/`) — Python + R estimation.
- **Frontend** (`frontend/`) — Next.js.

No GraphQL, no Kafka, no service mesh, no Kubernetes. ECS Fargate is
sufficient.

## Consequences

- Single deploy artifact per service. Roll-forward by tag.
- Local dev is `docker compose up`.
- Re-evaluate at >50 RPS sustained or >5 engineers in flight.
