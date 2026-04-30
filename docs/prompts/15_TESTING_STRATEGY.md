# PROMPT 15 — Testing Strategy (Cross-Cutting)

## When to use this prompt

Always. Every PR involves tests. This document defines the conventions across all layers so that a contributor in any module knows what's expected.

## Pre-flight

Read `00_CLAUDE.md` (the Testing Requirements section).

## Philosophy

Tests are not an obligation. They are the only mechanism that lets us trust our own results months from now, after the original author has forgotten the details and a referee is asking pointed questions. For a research project where every published number must be reproducible, test coverage is credibility.

Three principles:

1. **Test what would embarrass you if it broke silently.** A regression in chart styling is recoverable. A regression in elasticity estimation is a research integrity event. Allocate test budget proportional to consequence.
2. **Tests that don't run regularly don't exist.** All tests run in CI on every PR. No "manual smoke test" alibis.
3. **Failing tests block merges.** Not warnings. Not "we'll fix it later." If a test is unreliable, fix it or delete it.

## The test pyramid (per layer)

| Layer | Unit | Integration | E2E | Property | Visual | Load |
|-------|------|-------------|-----|----------|--------|------|
| Ingestion | ✓ (heavy) | ✓ | — | ✓ (parsers) | — | — |
| dbt | ✓ (column tests) | ✓ (singular) | — | — | — | — |
| Analytics | ✓ (heavy) | ✓ | — | ✓ (estimators) | — | — |
| API | ✓ | ✓ | — | — | — | ✓ |
| Frontend | ✓ | — | ✓ | — | ✓ | — |
| Infra | (terraform tests) | — | (smoke after apply) | — | — | — |

## Coverage thresholds

Enforced in CI. PRs that drop below threshold fail.

| Layer | Line coverage | Notes |
|-------|---------------|-------|
| Ingestion adapters | 80% | Critical paths (parsers, schemas, checkpoint) at 95% |
| Analytics — estimation | 90% | Critical paths at 95%; goldens enforce numerical regression |
| Analytics — proxies, capability | 85% | |
| API | 85% | All routes covered by integration tests |
| Frontend (lib/) | 70% | |
| Frontend (components/) | 50% | UI churn makes higher thresholds expensive |

## Conventions per test type

### Unit tests

- Pure functions only. No I/O.
- Fast (target < 100ms per test, < 30s total per package).
- Each test: one assertion or one logical group of assertions.
- Use `pytest` for Python, `vitest` for TypeScript, `testthat` for R.
- Fixtures in `tests/fixtures/`. Hand-curated, version-controlled, never auto-generated in CI.
- Naming: `test_<unit_under_test>_<scenario>_<expected>`. e.g., `test_parser_handles_malformed_xml_skips_record`.

### Integration tests

- Exercise real I/O: real database, real S3 (via MinIO in CI), real Prefect, real Redis.
- Slower (target < 5s per test).
- Run in CI in a separate job from unit tests.
- Use docker-compose to bring up dependencies.
- Each integration test is responsible for setup and teardown of its own data — never leave artifacts.

### Property-based tests (Hypothesis)

Required for:
- Every data parser. Property: parser doesn't crash on any well-formed input.
- Every estimator. Properties documented in `11_MODULE_ESTIMATION.md`.
- Every schema. Property: round-trip serialization preserves identity.

Property tests run with a fixed seed in CI for reproducibility, and a separate nightly job runs them with random seeds to discover new failures.

### Numerical regression tests

For estimators specifically. A "golden" output is committed to the repo for a known fixture input. CI compares new outputs to golden values.

Updating goldens requires:
- Explicit PI sign-off.
- An entry in `docs/decisions/` explaining the change.
- A note in `CHANGELOG.md` about which numbers changed.

This is intentionally heavy. The goldens are the official numbers.

### Contract tests (Schemathesis)

Run against the API in staging. Generates random requests against the OpenAPI spec and verifies:
- Every documented response shape is what the API actually returns.
- Every error response matches `ErrorResponse` schema.
- No 500s on any documented input.

Contract tests run in CI on every PR that touches `api/` or its OpenAPI spec.

### E2E tests (Playwright)

Critical user journeys, not exhaustive UI coverage:

1. Landing page → click a domain in heatmap → domain detail loads.
2. Landing page → methodology link → slider responds → ε̂ updates.
3. Domain detail → click "View specifications" → specifications table renders.
4. Domain detail → click "Reproduce" → reproduction bundle URL is valid.
5. API docs page → expand a route → "Try it" sends a real request and gets 200.
6. Cross-domain compare → select two domains → both render side-by-side.

Run on Chromium, Firefox, WebKit. Mobile viewports tested for the homepage and one domain page.

### Visual regression tests (Chromatic or Percy)

Snapshot:
- Landing page (desktop + mobile).
- Each domain page (one domain is enough).
- Methodology page.
- Cross-domain comparison page.

Visual diffs require explicit reviewer approval. Don't auto-accept.

### Load tests (k6)

Run weekly against staging:
- Sustained 100 RPS for 5 minutes on hot routes.
- Spike 500 RPS for 30 seconds.
- Verify p95 < 200ms, error rate < 0.1%.

Failures alert via the api-performance Grafana dashboard but don't fail CI (load tests are too noisy to gate merges on).

## Test data conventions

### Fixtures

`tests/fixtures/` directories contain hand-curated test data. Fixtures are:
- Small (< 1 MB unless explicitly justified).
- Realistic but synthetic — never copies of production data.
- Version-controlled.
- Documented in a `README.md` explaining what each fixture represents.

Generated test data (e.g., from Hypothesis) is not committed; it lives only during the test run.

### No production data in tests

Never. Even anonymized. Always use synthetic data.

If a test requires "realistic" volume or distribution, generate it deterministically from a seed. Document the generation in `tests/fixtures/<n>/generate.py`.

### Database state

Integration tests:
- Use a fresh database per test run.
- Apply schema migrations from scratch.
- Load only the fixtures the test needs.
- Tear down after.

Use `pytest-postgresql` and `pytest-asyncio` for Python.

## CI configuration

`.github/workflows/ci.yml` runs on every PR:

```yaml
jobs:
  lint:
    # ruff, ruff-format, prettier, eslint, mypy, tsc, terraform fmt, tflint
  
  unit-python:
    # pytest with coverage on changed packages
  
  unit-typescript:
    # vitest with coverage
  
  dbt-tests:
    # dbt parse, compile, test against DuckDB
  
  integration:
    # full docker-compose stack, integration tests
    
  contract-api:
    # schemathesis against staging
  
  e2e:
    # playwright against staging
  
  visual:
    # Chromatic
  
  cross-language:
    # python + R produce same numbers
```

Jobs run in parallel where possible. Total CI time target: < 15 minutes.

## Flaky test policy

A test that fails intermittently is worse than no test at all — it teaches contributors to ignore failures.

If a test is flaky:

1. **Quarantine immediately.** Mark with `@pytest.mark.flaky` or equivalent. Excluded from blocking CI.
2. **Open an issue with `flaky` label.**
3. **Fix or delete within two weeks.** No long-term flaky tests.

Quarantined tests are tracked on a Grafana panel. If the count exceeds 10, the team stops feature work and burns down flakes.

## Testing the tests

For critical paths (estimators, especially), mutation testing via `mutmut`:
- Introduces small changes to production code.
- Verifies that at least one test fails for each mutation.
- Surfaces gaps in test coverage that line coverage doesn't catch.

Run mutation tests nightly on `analytics/elasticity/`. Failures filed as issues with `test-gap` label.

## Hand-off

Before merging:

- [ ] All applicable test types ran.
- [ ] Coverage thresholds met.
- [ ] No newly introduced flakes.
- [ ] Goldens not changed without explicit sign-off.
- [ ] Contract tests pass (if touching API).
- [ ] Visual diffs approved (if touching UI).

Then merge.
