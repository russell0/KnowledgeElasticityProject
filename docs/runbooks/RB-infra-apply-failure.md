# RB — Terraform apply fails partway through

Production apply fails mid-run.

1. Page on-call. Do not retry without understanding state.
2. `terraform state list` to inspect partial application.
3. If safe, `terraform apply` again to converge. If not safe, `terraform
   state rm` resources you intend to recreate, then plan.
4. File a post-mortem.

Never run `terraform destroy` during incident response.
