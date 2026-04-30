# PROMPT 14 — Module Spec: Infrastructure

## When to use this prompt

When working in `infra/` — provisioning, modifying, deploying, or troubleshooting cloud infrastructure. Mistakes here cost real money and can take down the public dashboard.

## Pre-flight

1. Read `00_CLAUDE.md`.
2. Read `infra/README.md`.
3. Confirm you understand which environment (dev / staging / prod) you're touching.
4. If touching `prod`, confirm explicit PI sign-off via the PR.

## Architecture

```
infra/
├── README.md
├── bootstrap/                  # Run once. Creates state backend.
│   ├── main.tf
│   ├── outputs.tf
│   └── README.md
├── modules/                    # Reusable building blocks.
│   ├── network/                # VPC, subnets, NAT, security groups
│   ├── data/                   # RDS, S3, KMS
│   ├── compute/                # ECS cluster, task defs, ALB
│   ├── dns/                    # Route53 records
│   ├── observability/          # CloudWatch, Grafana integration
│   ├── ci/                     # OIDC roles for GitHub Actions
│   └── secrets/                # Secrets Manager wrappers
└── environments/
    ├── dev/                    # Cheap, ephemeral.
    ├── staging/                # Production-shaped, smaller scale.
    └── prod/                   # Real money, real users, real data.
```

## Locked decisions

- **IaC tool:** Terraform 1.7+. Never click in the AWS console for anything reproducible.
- **State backend:** S3 + DynamoDB lock table. Bootstrap creates these on first project setup.
- **Provider versions:** pinned in `versions.tf`. Updates go through a deliberate PR.
- **Region:** `us-east-1` primary, `us-west-2` for DR snapshots.
- **Naming:** every resource has tags `Project=keo`, `Environment=<env>`, `ManagedBy=terraform`, `Component=<module>`.
- **Secrets:** AWS Secrets Manager, never SSM Parameter Store, never `.env` files in repos.
- **No long-lived cloud creds in CI.** OIDC only.

## Module conventions

Every module under `infra/modules/<name>/` contains:

```
infra/modules/<name>/
├── README.md            # what this module provisions; inputs and outputs
├── main.tf              # the resources
├── variables.tf         # inputs (with descriptions and validation rules)
├── outputs.tf           # outputs (with descriptions)
├── versions.tf          # required provider versions
├── examples/
│   └── basic/           # minimal usage example
└── tests/
    └── basic.tftest.hcl # terraform test against the example
```

Every variable has:
- A `description` (mandatory).
- A `type` (mandatory, no `any`).
- Validation rules where the value space is constrained.
- A `default` only if it's truly optional. Required inputs have no default.

Every output has a description and is documented in the README.

## Environment conventions

Every environment under `infra/environments/<env>/` contains:

```
infra/environments/<env>/
├── README.md
├── main.tf              # composes modules
├── backend.tf           # S3 backend config (different state per env)
├── providers.tf         # provider config
├── variables.tf         # env-specific inputs
└── terraform.tfvars     # actual values (encrypted with sops if sensitive)
```

The environments are NOT identical sized copies of each other:
- **dev:** smallest viable. db.t4g.small, single-AZ, no DR replication, NAT gateway as a single instance, retention 7 days. Tear down nightly via cron.
- **staging:** production-shaped but smaller. db.r6g.large, multi-AZ, DR snapshots disabled, retention 14 days. Always-on for deploy testing.
- **prod:** as specified in the proposal cost model. db.r6g.xlarge, multi-AZ, cross-region snapshot replication, retention 30 days. Locked down.

## Sizing reference

| Resource | dev | staging | prod |
|----------|-----|---------|------|
| RDS instance | db.t4g.small | db.r6g.large | db.r6g.xlarge |
| RDS storage | 50 GB gp3 | 200 GB gp3 | 500 GB gp3 |
| RDS Multi-AZ | no | yes | yes |
| RDS backup retention | 7 days | 14 days | 30 days |
| RDS DR replica region | none | none | us-west-2 |
| S3 versioning | off | on | on |
| S3 cross-region replication | off | off | on (raw bucket only) |
| ECS task CPU | 0.25 vCPU | 1 vCPU | 2 vCPU |
| ECS task memory | 0.5 GB | 2 GB | 4 GB |
| ECS desired count | 1 | 2 | 2 (auto-scales to 6) |
| ALB | none (direct) | yes | yes |
| CloudFront | no | yes | yes |
| Auto-tear-down | nightly | never | never |

## Production change control

Changes to `infra/environments/prod/` are gated:

1. PR must be opened with a `terraform plan` output attached as a comment.
2. PR requires PI approval and one infra reviewer.
3. CI runs `tflint`, `tfsec`, `checkov`, and `terraform plan` automatically.
4. Merge to `main` triggers a manual approval step in GitHub Actions before `terraform apply` runs against prod.
5. The apply run records the full plan and result in CloudWatch.
6. If the apply fails partway through, the on-call is paged immediately and the runbook in `docs/runbooks/infra-apply-failure.md` is followed.

## Cost controls

The project's biggest financial risks:
- A runaway BigQuery query.
- An S3 bucket accidentally configured public with petabytes of data.
- An ECS service stuck in a crash loop generating thousands of CloudWatch ingestion charges.
- Forgotten dev environments left running.

Mitigations baked into infra:

- **AWS Budget alarms** at 50%, 80%, 100% of monthly budget. 100% pages on-call.
- **GuardDuty** enabled in all environments.
- **Public-access blocks** on every S3 bucket. Override requires PR explanation.
- **CloudWatch log retention** set to 30 days max in dev, 90 in staging, 180 in prod.
- **ECS service auto-rollback** on health check failure within 5 minutes.
- **BigQuery cost controls:** project-level daily quota of 1 TB queried in dev, 5 TB in prod. Set in `infra/modules/bigquery/`.
- **Dev tear-down:** EventBridge rule fires at 02:00 UTC nightly, runs Lambda that destroys dev resources unless tagged `KeepAlive=true`. Documented in `infra/modules/cost-control/`.

## Disaster recovery

Documented in `docs/runbooks/disaster-recovery.md`. Highlights:

- **RPO:** 1 hour for transactional data, 24 hours for raw archives.
- **RTO:** 4 hours for the public dashboard, 24 hours for full pipeline.
- **DR procedure rehearsed:** quarterly. Failover to us-west-2 and back. Document the drill in `docs/runbooks/dr-drill-<date>.md`.
- **Backup verification:** monthly. Restore a recent snapshot to a scratch RDS instance. Verify schemas and row counts.

## Secrets management

All secrets in AWS Secrets Manager. Standard helpers:

```python
# api/deps/secrets.py
from functools import lru_cache
import boto3, json

@lru_cache(maxsize=64)
def get_secret(name: str) -> dict:
    client = boto3.client("secretsmanager")
    response = client.get_secret_value(SecretId=f"keo/{name}")
    return json.loads(response["SecretString"])
```

Secrets are namespaced: `keo/<env>/<component>/<name>`. Example: `keo/prod/db/master-credentials`.

Rotation:
- Database credentials: automatic, every 30 days, via Secrets Manager rotation Lambda.
- Third-party API keys: manual, every 90 days, calendar reminder on PI.
- All rotation events logged.

Never:
- Commit secrets to git. `gitleaks` runs in CI and on pre-commit hooks.
- Read secrets from environment variables in code (env vars get into logs too easily). Always go through the secrets helper.
- Reuse secrets across environments. Each env has its own secret values.

## Observability scaffolding

Provisioned in `infra/modules/observability/`:

- **CloudWatch log groups** per service with the env-appropriate retention.
- **CloudWatch alarms** for CPU/memory/disk on every long-lived compute and storage resource.
- **Grafana Cloud workspace** federated with CloudWatch and Prometheus.
- **Sentry projects** per service (frontend, api, ingestion, analytics) provisioned via the Sentry Terraform provider.
- **PagerDuty service** wired to alarms; rotation initially: PI alone.

Dashboards are Grafana JSON in `infra/grafana-dashboards/`. They are version-controlled. Editing dashboards in the Grafana UI is allowed for exploration but changes are not permanent until committed back as JSON.

## Networking

- **VPC** per environment. CIDRs documented in `infra/modules/network/README.md`.
- **Subnets:** public, private (app), private (data). Three AZs in prod, two in staging, one in dev.
- **NAT gateway:** one per AZ in prod (HA), one shared in staging, instance-based NAT in dev.
- **Security groups** named explicitly: `keo-<env>-<component>-<purpose>`. Document allow rules.
- **No 0.0.0.0/0 ingress** except on ALBs serving public traffic.
- **VPC flow logs** enabled in staging and prod.

## Deploys (where infra meets app)

The infrastructure provisions the platform. The application deploys via:

1. Image build in CI → push to ECR.
2. ECS service updated with new task definition pointing to the new image.
3. ALB health checks gate traffic shift.
4. Old tasks drained.

Blue/green via CodeDeploy is set up in prod for the API and frontend services. Roll-forward via the same flow; rollback by re-deploying the previous Git tag.

## DNS and certificates

- Hosted zone in Route53: `knowledge-elasticity.org`.
- Apex (`knowledge-elasticity.org`) and `www` subdomain serve the frontend.
- `api.knowledge-elasticity.org` serves the public API.
- `experts.knowledge-elasticity.org` serves the expert survey app.
- `status.knowledge-elasticity.org` serves the status page (Statuspage.io or self-hosted Cachet).
- All certificates via ACM, auto-renewed.
- DNSSEC enabled.

## Hand-off

Before merging an infrastructure PR:

1. `terraform fmt` clean.
2. `tflint` and `tfsec` pass.
3. `checkov` passes (or any failures justified in PR description).
4. `terraform validate` passes.
5. `terraform plan` attached to the PR. Reviewer checks for unintended changes.
6. If touching `prod`, manual PI approval + change management entry in `docs/decisions/`.
7. Post-apply: verify resources via the AWS console; verify alarms healthy; smoke test the affected service.

Document any drift discovered (manual changes that diverged from the IaC) in a follow-up PR that brings IaC back into sync.
