# prod environment

**Real money, real users, real data.** Changes require:

1. PR with `terraform plan` output attached.
2. PI approval + one infra reviewer.
3. CI: tflint, tfsec, checkov, plan.
4. Manual approval in GitHub Actions before apply.

If apply fails partway through, page on-call and follow
`docs/runbooks/RB-infra-apply-failure.md`.
