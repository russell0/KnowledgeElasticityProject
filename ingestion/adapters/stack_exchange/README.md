# Stack Exchange adapter

The reference ingestion adapter. Other adapters follow this pattern.

## Source

- **What:** Stack Exchange Data Dump — quarterly XML dumps of posts, users, votes, comments, tags across all sites (Stack Overflow, Math.SE, CrossValidated, etc.).
- **License:** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Attribution + share-alike are honored on every page that surfaces derived data.
- **Cadence:** quarterly (Mar / Jun / Sep / Dec).
- **Volume:** ~80 GB compressed across all sites; ~60M posts.
- **URL:** <https://archive.org/details/stackexchange>.

## Schema (subset we extract)

| Field | Type | Notes |
|-------|------|-------|
| `Id` | int | Primary key |
| `PostTypeId` | int | 1 = question, 2 = answer |
| `CreationDate` | datetime | UTC |
| `Score` | int | net votes |
| `Tags` | string | space-delimited tags between angle brackets |
| `AnswerCount` | int | for questions only |
| `OwnerUserId` | int | nullable |
| `ParentId` | int | only set for answers |

## Local-dev quickstart

```bash
python -m ingestion.adapters.stack_exchange.pipeline \
    --start 2018-01-01 --end 2018-01-31 \
    --fixture ingestion/adapters/stack_exchange/tests/fixtures/posts.sample.xml \
    --out data/raw
```

## Cost characteristics

- Fetch: free.
- Storage: ~$2/month for the full archive in S3 Glacier IR.
- Compute: parse-once-per-quarter; ~30 minutes on a t4g.medium.

## Production runbook

See `docs/runbooks/RB-04-ingestion-failing.md`.

## Idempotency

Output filenames are content-addressed: `<source>/<entity>/<yyyymm>/<sha256[:16]>.ndjson`.
Re-running on the same input writes to the same path; the marker file
records the first-ingestion timestamp.
