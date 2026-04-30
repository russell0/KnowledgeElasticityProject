# PROMPT 09 — Module Spec: Ingestion Adapter

## When to use this prompt

When implementing a new ingestion adapter for any data source. The prompt encodes the architectural pattern that every adapter must follow.

## Pre-flight

Read `00_CLAUDE.md`. Read `ingestion/adapters/stack_exchange/` end-to-end as the reference implementation. Read the source's documentation, ToS, license, and any rate limits.

## What you're building

An ingestion adapter is a self-contained Python module under `ingestion/adapters/<source>/` with:
- A clear contract: given a time range, produce structured records of known schema in a known location.
- Idempotency: re-running on the same input produces identical output.
- Resumability: if interrupted, resumable from the last checkpoint without duplicating work.
- Cost awareness: estimates and reports cost; refuses dangerous operations without explicit override.
- Observability: structured logs and metrics emitted throughout.

## Mandatory directory structure

```
ingestion/adapters/<source>/
├── __init__.py
├── README.md                  # Explains the source, license, schema, examples
├── client.py                  # HTTP/SDK wrapper. Authentication. Rate limiting. Retries.
├── parser.py                  # Stream-parses raw responses into records.
├── schemas.py                 # Pydantic v2 models for entities. Source of truth for shape.
├── pipeline.py                # Prefect flow that orchestrates the full ingestion.
├── queries.sql                # If source is SQL/BigQuery. Otherwise omit.
├── config.py                  # Loads source-specific config from env/secrets.
├── checkpoint.py              # Tracks ingestion state for resumability.
├── cost.py                    # Cost estimation and budget enforcement.
├── tests/
│   ├── conftest.py
│   ├── test_client.py        # VCR cassettes
│   ├── test_parser.py        # Hypothesis property tests
│   ├── test_pipeline.py      # Integration with fixture data
│   └── fixtures/
│       └── small_sample.<format>
└── docs/                      # Source-specific design notes if needed
```

## Mandatory contract

Every adapter exposes a single public function in `pipeline.py`:

```python
@flow(name="ingest_<source>", task_runner=ConcurrentTaskRunner())
async def ingest(
    start_date: date,
    end_date: date,
    *,
    output_root: str,           # S3 prefix or local path for raw archive
    cost_limit_usd: float = 5.0,  # hard limit; flow refuses to exceed without override
    resume: bool = True,        # respect checkpoint, skip already-ingested ranges
    dry_run: bool = False,      # validate inputs and estimate cost without fetching
) -> IngestionReport:
    ...
```

`IngestionReport` is a Pydantic model containing: records ingested, bytes archived, cost incurred, errors encountered, time elapsed, output S3 paths, content hashes.

## Mandatory behaviors

### Authentication

Secrets come from AWS Secrets Manager via the standard helper. Never read from environment variables directly in adapter code. Never write secrets to logs.

### Rate limiting

Use `tenacity` for retry with exponential backoff. Honor `Retry-After` headers. Honor explicit rate limits documented by the source (e.g., NCBI E-utilities allows 3 req/sec without API key, 10 req/sec with).

### Idempotency

Output filenames use content addressing: `<source>/<entity>/<yyyymm>/<sha256>.<ext>`. Re-running the same fetch produces the same hash and overwrites no other data. The `_INGESTED_AT_<timestamp>` marker file records when the data was first ingested.

### Resumability

Checkpoint after each (entity, time-bucket) completes. The checkpoint records: source, entity, bucket, status, start_time, end_time, records_count, output_path. Stored in PostgreSQL `ingestion_checkpoints` table with index on `(source, entity, bucket)`.

### Cost awareness

Before any fetch, estimate cost using:
- Number of API calls projected.
- Bytes to be downloaded.
- Cloud-service costs (BigQuery query bytes, S3 PUT requests).

If projected cost exceeds `cost_limit_usd`, raise `CostBudgetExceeded` with details. Allow override only via explicit `force=True` parameter.

After ingestion completes, log the actual cost incurred. Cost variance > 20% from estimate triggers a warning.

### Observability

Emit structured logs at INFO for every (entity, bucket) start/complete. WARN for retries. ERROR for failures. CRITICAL for data integrity issues.

Emit Prometheus metrics:
- `ingestion_records_total{source, entity}` (counter)
- `ingestion_bytes_total{source, entity}` (counter)
- `ingestion_duration_seconds{source, entity}` (histogram)
- `ingestion_errors_total{source, entity, type}` (counter)
- `ingestion_cost_usd{source}` (gauge)

### Error handling

Three classes of errors:
1. **Transient** (network, rate limit, 5xx): retry up to 5 times with backoff.
2. **Recoverable** (specific records malformed): log, skip the record, continue. Track via the malformed-records counter.
3. **Fatal** (auth failure, schema change, source unavailable): fail fast, alert.

Never silently swallow errors. Every skipped record is logged with enough detail to investigate.

### Schema validation

Every record is validated against the Pydantic schema before being written. Validation failures are logged with the record ID and the validation error. Records failing validation go to a quarantine path `<source>/quarantine/<yyyymm>/<sha256>.json` for manual inspection.

If quarantine count for a run exceeds 1% of total records, the flow fails.

## Testing requirements

### Unit tests

- `test_client.py`: VCR cassettes for HTTP. Cassettes are committed to the repo. Don't fetch live data in unit tests.
- `test_parser.py`: Hypothesis property-based tests on the parser. Generate diverse inputs; assert invariants (no duplicate IDs, monotonic timestamps, valid types).
- `test_schemas.py`: round-trip serialization tests for every Pydantic model.
- `test_checkpoint.py`: simulate interruption and resumption.
- `test_cost.py`: verify cost estimates against known fixtures.

### Integration tests

- `test_pipeline.py`: runs the flow against a small fixture (1MB max) end-to-end. Verifies records land in S3, schemas are correct, checkpoints update, metrics emit.
- Run integration tests against MinIO in CI.

### Coverage threshold

80% line coverage minimum. Critical paths (parser, schema validation, checkpoint logic) require 95%.

## README.md mandatory contents

Every adapter's README documents:
- Source name and URL.
- License of the data.
- Our authority to use the data (ToS quote if relevant).
- Schema overview with link to `schemas.py`.
- Update cadence (how often does the source change? how often do we re-ingest?).
- Cost characteristics.
- Known issues and limitations.
- Local-dev quickstart: how to run against the fixture.
- Production runbook reference.

## Hand-off

When the adapter is ready:
1. Open a PR with all of the above.
2. Run the adapter against a one-week slice of real data in staging.
3. Verify records land correctly. Verify cost matches estimate.
4. Run dbt tests against the staging output to confirm schema compliance.
5. Document any source-specific quirks discovered in the README.
6. Get review from PI and at least one other engineer.

Then merge.
