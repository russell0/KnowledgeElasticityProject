# Changelog

All notable changes to KEO are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Versioning: [SemVer](https://semver.org/).

## [Unreleased]

## [0.1.0] — 2026-04-29

### Added

- Initial repository scaffolding per `docs/prompts/03_PHASE_1_FOUNDATION.md`.
- CLAUDE.md, DESIGN_SYSTEM.md, PRE_REGISTRATION.md.
- Synthetic data generator producing realistic monthly panels for all eight domains (Jan 2018 → 2026-04).
- Real estimation pipeline (reduced-form DiD, structural recovery, IV, synthetic control, robustness suite).
- FastAPI service with read-only public routes.
- Next.js 15 frontend implementing the design system.
- dbt project with staging → intermediate → marts layered architecture.
- Stack Exchange ingestion adapter as reference implementation.
- Terraform modules for network, data, compute, dns, observability, ci, secrets, cost-control.
- CI workflows: ci, deploy-staging, deploy-prod, nightly.
- Top-10 operational runbooks.
- Initial ADRs documenting locked decisions.

### Status

- Pre-registration is unsigned. No analyses claiming primary status may run.
- Data is synthetic. Marked clearly across surfaces.
- Infrastructure is not applied to any cloud account.

[Unreleased]: https://github.com/example/keo/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/example/keo/releases/tag/v0.1.0
