# bootstrap/

One-time setup. Creates the S3 bucket + DynamoDB lock table that the rest
of the Terraform configurations use as their backend.

```bash
cd infra/bootstrap
terraform init
terraform apply -var "state_bucket_name=keo-tfstate-<your-aws-account-id>"
```

Outputs the bucket and lock table names. Update `infra/environments/*/backend.tf`
with the bucket name before running other environments.
