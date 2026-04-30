# PROMPT 16 — Operations and Runbooks

## When to use this prompt

When something is broken in production, when on-call gets paged, when planning maintenance, or when establishing on-call procedures. Operations is where research credibility lives or dies.

## Pre-flight

Read `00_CLAUDE.md`. Read `infra/README.md`. Skim the runbooks in `docs/runbooks/`.

## On-call structure

KEO is small. The on-call rotation is initially:

- **PI** (Russell Hanson): 100% of on-call hours through phase 3 launch.
- After phase 3: PI shares with one engineer who has been with the project at least three months. 50/50 weekly rotation.
- After phase 5: rotation expands to all engineers who have shipped to production.

On-call responsibilities:

- Respond to PagerDuty alerts within 15 minutes during business hours, 30 minutes off-hours.
- Triage. Decide: page someone else? Fix now? File an issue and wait?
- For sev-1 incidents: post status updates to status.knowledge-elasticity.org every 30 minutes until resolved.
- Write a post-mortem within 5 business days for any sev-1 or sev-2 incident.

## Severity levels

| Sev | Definition | Examples | Response time | Communication |
|-----|------------|----------|---------------|---------------|
| **Sev-1** | Public dashboard down or showing wrong data | dashboard 5xx, displayed numbers don't match data, security breach | Page immediately, even at night | Public status page; tweet within 1h |
| **Sev-2** | Significant degradation, partial outage | API slow, one domain page broken, ingestion stuck | Page during business hours, queue overnight | Internal notification, status page if customer-visible |
| **Sev-3** | Bug or issue with user-visible workaround | typo in chart caption, stale data on one panel | File an issue, no page | None |
| **Sev-4** | Internal-only issue | dev environment broken, monitoring noisy | File an issue, address during normal work | None |

## The top-ten failure modes (with runbooks)

Each runbook lives in `docs/runbooks/<id>.md`. Keep them short — long runbooks get ignored under stress. Format: symptoms / triage / fix / verify / follow-up.

### RB-01: API returns 5xx on `/api/v1/domains/{id}`

**Symptoms:** Dashboard shows blank domain pages. CloudWatch shows 5xx spike.

**Triage:**
- Check `/api/v1/system/health` — is the database reachable?
- Check the api-performance Grafana dashboard.

**Fix:**
- If database connection pool exhausted: scale ECS task count up via ASG.
- If a specific query is timing out: identify via Grafana traces, kill the query, file a perf issue.
- If a deploy went bad: roll back to previous Git tag via the deploy workflow.

**Verify:** API returns 200 on `/api/v1/domains/swe`. Synthetic monitoring back to green.

**Follow-up:** Post-mortem if sev-1.

### RB-02: Dashboard shows stale data

**Symptoms:** "Last updated" timestamp is > 24h old. Estimates haven't refreshed.

**Triage:**
- Check Prefect — did the latest estimate flow run?
- Check ingestion freshness — did the inputs land?
- Check dbt run logs.

**Fix:**
- If ingestion failed: see RB-04.
- If dbt failed: check `dbt run` logs for the failing model. Common causes: schema change, source not refreshed.
- If estimation failed: check MLflow run for the failing run. Rerun manually with `make estimate-rerun ESTIMATE_ID=...`.

**Verify:** Dashboard timestamp updated. Latest estimate visible.

**Follow-up:** If recurring, increase observability on the failing step.

### RB-03: Cost alarm fires (daily AWS spend > budget)

**Symptoms:** Budget alarm via PagerDuty.

**Triage:**
- Check Cost Explorer — which service? Which region? Which tag?
- Check for unusual activity: new ingestion job, runaway BigQuery query, log-volume spike.

**Fix:**
- Stop the offending workload immediately.
- Apply per-resource cost limits if not already in place.

**Verify:** Daily spend back to expected level.

**Follow-up:** Document the root cause. Add a guardrail.

### RB-04: An ingestion adapter is failing

**Symptoms:** Source freshness alert. Repeated errors in a Prefect flow.

**Triage:**
- Read the Prefect run logs.
- Check whether it's transient (network, rate limit) or persistent (auth failure, schema change at source).

**Fix:**
- Transient: re-run the flow. Verify retries are working.
- Auth: rotate credentials via Secrets Manager. Update the secret. Re-run.
- Schema change: read the source's release notes. Update the parser. Open PR. Re-run after merge.
- Source unavailable for an extended period: file an issue, communicate via status page if material.

**Verify:** Records flowing again. dbt downstream models green.

**Follow-up:** If schema changed, update `docs/data_sources/<source>.md` and `CHANGELOG.md`.

### RB-05: An estimate doesn't reproduce

**Symptoms:** `make reproduce ESTIMATE_ID=...` produces output that disagrees with the published numbers.

This is the most serious issue KEO can have. Reproducibility is our central credibility claim.

**Triage:**
- Reproduce the reproduction failure. Document exact diff.
- Check: same code SHA? Same data version? Same container?
- If any "no": that's the bug.

**Fix:**
- Identify which component drifted (code, data, container).
- Decide: was the original wrong, or is the current run wrong?
- If original wrong: this is a public correction event. Update the published estimate. Disclose in `CHANGELOG.md` and via the status page.
- If current run wrong: fix the drift. Re-publish the original.

**Verify:** Reproduction succeeds.

**Follow-up:** This is always sev-1 with a mandatory post-mortem.

### RB-06: Database disk fills up

**Symptoms:** RDS storage alarm. Writes failing.

**Triage:**
- `SELECT pg_database_size(...)` on relevant databases.
- Identify the largest tables.

**Fix:**
- Short term: increase storage via RDS modify (no downtime for gp3 expansion).
- Medium term: archive old data to S3 if appropriate. Consider partitioning.

**Verify:** Storage utilization back below 70%.

**Follow-up:** Adjust auto-scaling threshold if it's too tight.

### RB-07: TLS certificate expiring soon

**Symptoms:** Certificate Manager alarm.

ACM auto-renews, so this should never fire. If it does, something is wrong with the renewal validation.

**Triage:**
- Is DNS validation passing?
- Is the certificate still in use?

**Fix:**
- Manually rotate via ACM console. Update CloudFront / ALB.

**Follow-up:** Identify why auto-renewal failed. File an issue.

### RB-08: Public S3 bucket exposed

**Symptoms:** GuardDuty finding or external report.

**Triage:**
- Confirm the bucket and the exposure.

**Fix immediately:**
- Block public access on the bucket.
- Audit who accessed during the exposure window via S3 access logs.
- If sensitive data was exposed: disclose per security policy.

**Verify:** Public access blocked. No further requests visible.

**Follow-up:** Mandatory sev-1 post-mortem. Disclosure policy invoked.

### RB-09: Frontend deploy fails health check

**Symptoms:** ECS deploy stuck at the new task version. Old version still serving.

**Triage:**
- Check the new task's CloudWatch logs.
- Check the ECS event log.

**Fix:**
- If the new image has a bug: roll back by re-deploying the previous Git tag.
- If a config change is missing: deploy the config and re-trigger.

**Verify:** Health checks green. Traffic on new version.

**Follow-up:** Why didn't the bug surface in CI? File a test gap.

### RB-10: Sev-1 alert during off-hours

**Symptoms:** PagerDuty page outside business hours.

**Triage:**
- Acknowledge the page within the response window.
- Read the alert. Decide whether it's a real sev-1 or the alert is too sensitive.

**Fix:**
- Real sev-1: follow the relevant runbook above.
- False positive: silence the alert temporarily, file an issue to tune it.

**Follow-up:** All off-hours pages get reviewed in the weekly ops meeting.

## Status page

`status.knowledge-elasticity.org` is publicly accessible.

- **Components tracked:** Dashboard (frontend), API, Ingestion pipeline, Reproduction service.
- **Update cadence:** Within 15 minutes of any sev-1, every 30 minutes until resolved.
- **Honesty:** Status pages that always say "All Systems Operational" are useless. Be honest. Acknowledge degradations.
- **Tone:** Calm, factual, brief. No corporate-speak.

Operated via Statuspage.io or self-hosted Cachet (decision in `docs/decisions/0007-status-page.md`).

## Post-mortems

For every sev-1 and sev-2:

- Drafted within 5 business days.
- Lives in `docs/postmortems/<date>-<short-title>.md`.
- Format:
  - Summary
  - Timeline (in UTC, with action attribution)
  - Root cause
  - Contributing factors
  - What went well
  - What went poorly
  - Action items (each with owner and due date)
- Published publicly unless it contains security details.

Post-mortems are blameless. The goal is system improvement, not assigning fault.

## Maintenance windows

- **Standard maintenance:** Tuesdays 14:00–16:00 UTC. Posted to status page 7 days in advance.
- **Emergency maintenance:** as needed, with as much notice as possible.
- **No silent maintenance.** Every change to production is announced.

## Capacity planning

Monthly review:
- Storage growth trajectory across S3, RDS, archive.
- Compute utilization on ECS.
- BigQuery query volume.
- Bandwidth from CloudFront.

If any line is on track to exceed budget within 90 days, file a capacity-planning issue.

## Hand-off

When you finish operational work:

- Update the relevant runbook if you learned something new.
- Close the alert / page in PagerDuty.
- File follow-up issues for action items.
- For sev-1 / sev-2, schedule the post-mortem meeting.
