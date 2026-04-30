# PROMPT 13 — Module Spec: API Service

## When to use this prompt

When implementing or modifying anything in `api/`. The API is the contract between the analytics layer and the dashboard, plus the public interface for academic users.

## Pre-flight

1. Read `00_CLAUDE.md`.
2. Review existing routes in `api/routes/`.
3. Check the OpenAPI spec at `/docs` on a running instance.

## Architecture

```
api/
├── main.py                     # FastAPI app factory; entrypoint
├── config.py                   # Settings via pydantic-settings
├── routes/
│   ├── __init__.py
│   ├── domains.py
│   ├── estimates.py
│   ├── effort.py
│   ├── capability.py
│   ├── reproduce.py
│   └── system.py               # /healthz, /readyz, /version
├── models/                     # Pydantic v2 response models
│   ├── domain.py
│   ├── estimate.py
│   ├── effort.py
│   └── ...
├── services/                   # Business logic
│   ├── domain_service.py
│   ├── estimate_service.py
│   └── ...
├── repositories/               # Database access
│   ├── domain_repo.py
│   ├── estimate_repo.py
│   └── ...
├── middleware/
│   ├── auth.py
│   ├── rate_limit.py
│   ├── request_id.py
│   ├── cors.py
│   └── timing.py
├── deps/                       # Dependency injection
│   ├── db.py
│   ├── cache.py
│   └── auth.py
└── tests/
    ├── unit/
    ├── integration/
    └── contract/
```

## Stack

- FastAPI + Pydantic v2
- async SQLAlchemy 2.0
- asyncpg for PostgreSQL
- Redis for response caching (optional, ALB caching is primary)
- Uvicorn behind ALB

## API design principles

### Versioning

All routes prefixed with `/api/v1/`. Breaking changes go to `/api/v2/`. Old versions deprecated for 6 months minimum after a new one ships.

### Resource-oriented

Routes follow REST conventions:
- `GET /api/v1/domains` — list
- `GET /api/v1/domains/{id}` — detail
- `GET /api/v1/domains/{id}/effort` — sub-resource
- `GET /api/v1/estimates/{id}` — by primary key
- `GET /api/v1/estimates?domain_id=swe&latest=true` — query

No PUT/POST/DELETE on the public API. Writes happen via internal admin endpoints (in `api/routes/admin/`) protected by Clerk auth.

### Response shapes

Lists return `PaginatedResponse[T]`:

```python
class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    next_page_url: Optional[str]
    prev_page_url: Optional[str]
```

Single resources return the resource directly. Errors return `ErrorResponse`:

```python
class ErrorResponse(BaseModel):
    error: ErrorCode
    message: str
    details: Optional[dict]
    request_id: str
```

### Status codes

- 200 for successful reads.
- 400 for malformed requests.
- 404 for resources that don't exist.
- 422 for valid JSON but invalid semantics (Pydantic validation).
- 429 for rate limiting.
- 500 for server errors (logged, paged).
- 503 for graceful degradation (database unavailable).

### Idempotency

All GETs are idempotent. We don't have writes on the public API.

## Authentication

The public read API does not require auth. Rate limiting is per-IP.

The admin API (used for triggering estimate runs, managing the expert survey, etc.) requires Clerk JWT in Authorization header. Specific endpoints check specific roles.

## Rate limiting

Implemented via `slowapi` (Redis-backed):
- 100 requests per minute per IP for public routes.
- 1000 requests per hour per IP.
- Bulk download endpoints have separate budgets (10 per day per IP).

429 response includes `Retry-After` header.

## CORS

```python
allow_origins = [
    "https://knowledge-elasticity.org",
    "https://www.knowledge-elasticity.org",
    "https://staging.knowledge-elasticity.org",
]
allow_methods = ["GET", "OPTIONS"]
allow_headers = ["*"]
allow_credentials = False
```

Researchers can request additional origins via a documented process.

## Database access

### Connection pooling

asyncpg pool sized to (CPU cores × 4). Connection acquire timeout: 5 seconds. Statement timeout: 30 seconds.

### Repositories

All database access goes through repositories. Routes never touch SQLAlchemy directly.

```python
class DomainRepository:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_id(self, domain_id: DomainId) -> Optional[Domain]:
        ...
    
    async def list_all(self) -> list[Domain]:
        ...
```

Repositories return ORM entities or domain objects; services translate to API response models.

### Read-only stance

The API is read-only for the public surface. Repositories don't even have create/update/delete methods for the public data. Estimate ingestion happens via a separate Prefect flow that writes directly to the database.

## Caching

Three layers:
1. **CDN (CloudFront)** for static-ish endpoints. Cache headers on relevant routes.
2. **Application cache (Redis)** for expensive computations. TTL 5 minutes for hot routes.
3. **HTTP-level** with ETags on detail routes.

Don't cache anything that changes frequently. The `/api/v1/domains/{id}/effort` endpoint is cached for 1 hour; the `/api/v1/estimates/{id}` endpoint is cached indefinitely (estimates are immutable).

## Performance targets

- p50 latency: < 50ms for cached routes, < 100ms for uncached.
- p95 latency: < 200ms.
- p99 latency: < 500ms.

If a route exceeds these in production, optimize or pre-compute.

## Observability

### Structured logging

JSON logs to CloudWatch:

```json
{
  "level": "info",
  "timestamp": "2026-04-27T10:30:00Z",
  "request_id": "req_abc123",
  "method": "GET",
  "path": "/api/v1/domains/swe",
  "status": 200,
  "duration_ms": 32,
  "user_agent": "...",
  "ip": "anonymized"
}
```

IPs are hashed before logging. We don't log PII or query parameters that might contain PII.

### Metrics

Prometheus via `prometheus-fastapi-instrumentator`:
- `http_requests_total{method, path, status}`
- `http_request_duration_seconds{method, path}` (histogram)
- `db_query_duration_seconds{query_name}`
- `cache_hits_total{cache_name}` and `cache_misses_total`

### Tracing

OpenTelemetry traces sent to Grafana Tempo. Every request gets a trace ID exposed in response headers.

### Error tracking

Sentry catches exceptions. All exceptions tagged with `request_id` so logs and Sentry can be correlated.

## Testing

### Unit tests

Service layer tests mock repositories. Repository tests use a real PostgreSQL via `pytest-postgresql`.

### Integration tests

Spin up the full stack via docker-compose. Run `pytest --base-url=http://localhost:8000` against the running stack.

### Contract tests

OpenAPI spec is committed. CI runs `schemathesis` against the running API to verify the spec is accurate.

### Load tests

Run `k6` weekly against staging:
- Sustained 100 RPS for 5 minutes on hot routes.
- Spike test: 500 RPS for 30 seconds.
- Verify p95 stays under 200ms.

Failures alert on the api-performance Grafana dashboard.

## Documentation

Every route has:
- A docstring with description, parameters, response shape.
- An OpenAPI summary.
- An example request and response in the docstring (used by the OpenAPI explorer).

The `/docs` endpoint is enabled in production (it's a public API).

## Hand-off

Before merging an API PR:
1. All tests pass.
2. OpenAPI spec is regenerated (`make api-spec`).
3. Schemathesis contract tests pass.
4. Load tests on the changed routes pass.
5. CHANGELOG.md updated.
6. If breaking change, version bump and migration plan documented.

Then merge.
