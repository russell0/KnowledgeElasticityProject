# RB-01 — API returning 5xx on `/api/v1/domains/{id}`

**Symptoms.** Dashboard shows blank domain pages. CloudWatch shows 5xx spike.

## Triage

- `GET /readyz` — is the database reachable?
- Check Grafana **api-performance** dashboard.

## Fix

- DB connection pool exhausted → scale ECS task count up.
- Specific query timing out → identify in Grafana traces, kill, file perf issue.
- Bad deploy → roll back to previous Git tag via the deploy workflow.

## Verify

`/api/v1/domains/swe` returns 200. Synthetic monitoring back to green.

## Follow-up

Post-mortem if sev-1.
