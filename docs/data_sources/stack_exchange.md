# Stack Exchange Data Dump

- **What it is.** Quarterly XML dumps of all posts, users, votes, and tags across all Stack Exchange sites (Stack Overflow, Math.SE, CrossValidated, etc.).
- **License.** [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Attribution + share-alike honored.
- **URL.** <https://archive.org/details/stackexchange>.
- **Cadence.** Quarterly.
- **Volume.** ~80 GB compressed across all sites; ~60M posts.
- **Cost.** Free retrieval; ~$2/month S3 Glacier IR storage.

## Fields we extract

| Field | Type | Notes |
|-------|------|-------|
| `Id` | int | primary key |
| `PostTypeId` | int | 1=question, 2=answer |
| `CreationDate` | datetime | UTC |
| `Score` | int | net votes |
| `Tags` | string | space-delimited tags between angle brackets |
| `AnswerCount` | int | for questions only |
| `OwnerUserId` | int | nullable |

## Domain mapping

| Domain | Stack Exchange site |
|--------|---------------------|
| `swe`  | Stack Overflow |
| `math` | mathematics + mathoverflow + matheducators |
| `stats`| stats + datascience |

## Privacy

Individual usernames are aggregated immediately at ingestion — we never
propagate per-user identifiers past the staging layer.
