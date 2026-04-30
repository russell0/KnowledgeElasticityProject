# data module

Provisions RDS PostgreSQL 16, four S3 buckets (raw, derived, artifacts, logs),
and a customer-managed KMS key for encryption-at-rest.

All buckets are versioned, encrypted, and public-access-blocked.
