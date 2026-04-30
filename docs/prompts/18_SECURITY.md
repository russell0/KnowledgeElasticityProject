# PROMPT 18 — Security

## When to use this prompt

Always, but especially when adding authentication, handling secrets, integrating a third-party service, deploying to prod, or responding to a security finding.

## Pre-flight

Read `00_CLAUDE.md`, `14_MODULE_INFRASTRUCTURE.md`, `17_DATA_GOVERNANCE.md`.

## Threat model

KEO is a public research dashboard with a small admin surface. The realistic threats:

| Threat | Likelihood | Impact | Mitigation focus |
|--------|------------|--------|-----------------|
| Public S3 bucket misconfiguration | Medium | High | Bucket policies, GuardDuty, automated scans |
| Credential leakage in code or logs | Medium | High | gitleaks, secrets manager, log sanitization |
| Vulnerable dependency exploited | High | Medium | Dependabot, Snyk, weekly review |
| DoS against public dashboard | Medium | Low | CloudFront, rate limiting, ALB capacity |
| Tampering with published numbers | Low | Existential | Reproducibility infrastructure, content addressing, immutable archives |
| Account takeover (admin) | Low | High | Clerk + 2FA mandatory, role audit |
| Supply chain attack on a dependency | Low | High | Pinned versions, lockfile review, SBOM |
| Insider threat | Very low | High | Access logs, code review, principle of least privilege |
| Phishing of expert assessors | Low | Low | Magic-link auth, no shared credentials |
| Data exfiltration of PII | Low | Medium | PII minimization, access logging, encryption |

The threat we take most seriously is **tampering with published numbers**. The whole project rests on the public being able to trust the numbers we publish. Anything that compromises that trust is treated as sev-1.

## Defense layers

### Code security

**Linters and scanners on every PR:**
- `bandit` for Python.
- `eslint-plugin-security` for TypeScript.
- `gitleaks` for secret scanning.
- `semgrep` with rule packs for OWASP top 10.
- `tfsec` and `checkov` for Terraform.

PRs failing any of these don't merge unless the finding is explicitly justified.

**Code review:**
- Two reviewers required for `main` branch merges into security-sensitive paths (`api/middleware/`, `infra/`, secrets handling).
- One reviewer for everything else, plus passing CI.

**Dependency management:**
- Lockfiles committed (`uv.lock`, `pnpm-lock.yaml`, `package-lock.json`, `requirements.txt`).
- Dependabot auto-PRs for security patches.
- Snyk weekly scan.
- Dependency upgrades reviewed by a human; we don't auto-merge.
- New dependencies require an entry in `docs/decisions/`.

**SBOM:**
- Generated via `syft` on every release.
- Published alongside container images.

### Application security

**Authentication:**
- Public API: no auth, rate limited.
- Admin API: Clerk JWT, role-based access, 2FA mandatory.
- Expert survey: magic links, single-use tokens, 15-minute expiry.
- No password authentication anywhere.

**Authorization:**
- Roles: `viewer` (read internal admin views), `analyst` (trigger estimates), `admin` (manage experts, change config), `superadmin` (PI-only).
- Role assignments logged. Quarterly review.

**Input validation:**
- All API inputs validated by Pydantic before reaching business logic.
- Path parameters and query params typed and constrained.
- File uploads (admin only): MIME-type checked, size-limited, virus-scanned via ClamAV.

**Output encoding:**
- React handles XSS by default; `dangerouslySetInnerHTML` reviewed line-by-line.
- API responses are always JSON; never HTML or templating.
- Logs sanitize URLs, headers, and bodies before writing.

**HTTP security headers:**
```
Strict-Transport-Security: max-age=63072000; includeSubDomains; preload
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; frame-ancestors 'none'
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), camera=(), microphone=()
```

Configured at the CloudFront and ALB layers. Tested via Mozilla Observatory; target grade A+.

**Rate limiting:**
- Public API: 100 req/min/IP, 1000 req/hour/IP.
- Admin API: 30 req/min/user.
- Bulk download endpoints: 10/day/IP.
- 429 includes `Retry-After`. Persistent violators IP-blocked for 1 hour.

**CORS:**
- Strict allow-list (see `13_MODULE_API.md`).
- No wildcards.
- Credentials disabled.

### Infrastructure security

**Network:**
- VPC isolation per environment.
- Private subnets for compute and data.
- No 0.0.0.0/0 ingress except on ALBs.
- Security groups follow least-privilege.

**Encryption:**
- At rest: KMS-encrypted on RDS, S3, EBS. Customer-managed keys for sensitive data.
- In transit: TLS 1.2+ on all public endpoints. TLS internal where reasonable (between ALB and ECS uses TLS terminated at ALB; ECS-to-RDS uses TLS).
- Key rotation: automatic for AWS-managed keys; annual for customer-managed.

**Identity:**
- AWS access via IAM roles with OIDC for CI.
- No IAM users with long-lived access keys.
- Console access via SSO (AWS IAM Identity Center).
- All admin actions logged via CloudTrail.

**Logging and monitoring:**
- CloudTrail enabled in all regions.
- VPC flow logs in staging and prod.
- GuardDuty enabled in all environments.
- Alerts on: console root login, IAM policy changes, S3 public-access changes, security-group rule changes.

### Secrets

See `14_MODULE_INFRASTRUCTURE.md` Secrets section. Summary:
- AWS Secrets Manager only.
- Namespaced: `keo/<env>/<component>/<n>`.
- Auto-rotated where supported (RDS).
- Never in git, env vars, or logs.
- `gitleaks` blocks commits with apparent secrets.

### Backups and recovery

See `14_MODULE_INFRASTRUCTURE.md` DR section. Verified quarterly.

Backups are themselves secured:
- Encrypted with separate KMS keys.
- Cross-region replicated (prod only).
- Restore tested monthly to scratch instance.

## Vulnerability disclosure

`security.txt` at `https://knowledge-elasticity.org/.well-known/security.txt` per RFC 9116:

```
Contact: mailto:security@knowledge-elasticity.org
Expires: 2027-12-31T23:59:59Z
Acknowledgments: https://knowledge-elasticity.org/security/acknowledgments
Preferred-Languages: en
Canonical: https://knowledge-elasticity.org/.well-known/security.txt
Policy: https://knowledge-elasticity.org/security/policy
```

The policy commits to:
- Acknowledging reports within 5 business days.
- Not pursuing legal action against good-faith researchers.
- Crediting reporters with their permission.
- 90-day disclosure window.

A bug bounty is not currently funded. Researchers are credited and offered swag.

## Penetration test

External pen test in phase 3 (pre-launch) and annually thereafter. Findings logged as issues with `security` label and prioritized as sev appropriate to severity.

## Incident response

Sev-1 security incidents follow a specific playbook in `docs/runbooks/security-incident.md`:

1. **Contain** — stop the active threat (revoke credentials, block IPs, disable affected service).
2. **Assess** — determine scope. What data was exposed? For how long? To whom?
3. **Communicate** — internal first (PI, advisory board if material), then external if required by privacy obligations or material to users.
4. **Remediate** — fix the vulnerability, deploy the fix, verify.
5. **Document** — full post-mortem, public if appropriate.

Disclosure obligations:
- PII breaches: per applicable law (GDPR if EU residents affected, US state laws).
- Compromised public numbers: disclose via status page and CHANGELOG even if no legal obligation. Credibility > silence.

## Hand-off

When merging anything security-sensitive:

- [ ] All scanners (gitleaks, semgrep, bandit, eslint-security, tfsec, checkov) clean.
- [ ] Two reviewers approved.
- [ ] No new long-lived credentials introduced.
- [ ] No new public network exposure.
- [ ] Security headers tested.
- [ ] If touching auth: tested with both authorized and unauthorized requests.
- [ ] Documentation updated in `docs/decisions/` for any meaningful change.

Then merge.
