# network module

Provisions a VPC with three subnet tiers (public / private-app / private-data)
across `az_count` availability zones, plus internet + NAT gateways.

## Inputs

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `name_prefix` | string | — | Tag prefix (e.g., `keo-prod`) |
| `cidr_block` | string | `10.40.0.0/16` | VPC CIDR |
| `az_count` | number | `2` | Number of AZs |
| `tags` | map(string) | `{}` | Common tags |
