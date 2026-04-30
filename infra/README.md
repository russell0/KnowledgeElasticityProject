# infra/ — Terraform IaC

AWS-only. Region `us-east-1` primary, `us-west-2` for DR snapshots.

## Layout

```
infra/
├── bootstrap/                  one-time setup of the state backend
├── modules/                    reusable building blocks
│   ├── network/                VPC, subnets, NAT, security groups
│   ├── data/                   RDS, S3, KMS
│   ├── compute/                ECS cluster, task definitions, ALB
│   ├── dns/                    Route53 records
│   ├── observability/          CloudWatch log groups, alarms
│   ├── ci/                     OIDC IAM role for GitHub Actions
│   ├── secrets/                Secrets Manager wrappers
│   └── cost-control/           budgets, dev tear-down
└── environments/
    ├── dev/                    cheap, ephemeral, nightly tear-down
    ├── staging/                production-shaped, smaller scale
    └── prod/                   real money, real users
```

## First-time setup

```bash
cd infra/bootstrap
terraform init
terraform apply               # creates the S3 state bucket + DynamoDB lock table
```

Then for each environment:

```bash
cd infra/environments/dev
terraform init
terraform plan
terraform apply
```

## Production change control

Changes to `infra/environments/prod/` require:

1. PR opened with `terraform plan` output attached.
2. PI approval + one infra reviewer.
3. CI runs `tflint`, `tfsec`, `checkov`, `terraform plan`.
4. Merge triggers a manual approval step in GitHub Actions.

See `docs/runbooks/RB-infra-apply-failure.md` for what to do if an apply
fails partway through.

## Status

This directory contains **real Terraform** that has not been applied to any
AWS account. Applying requires the user's credentials and PI sign-off.
`make infra-plan ENV=dev` runs `terraform plan` locally without a backend.
