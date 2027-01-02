# Prior art (kept with the idea)

This note records prior art reviewed during PFCT runs so later readers can check novelty claims.

## Products / projects
- `postgres-embedded` / `embedded-postgres` lineage (Python, bundled PostgreSQL binaries, pytest plugin) - local embedded Postgres lifecycle.
- `pgserver` (Python) - pip-installable Postgres wrapper.
- `testing.postgresql` (Python) - ephemeral Postgres for tests.
- `testcontainers-postgres` (Java/Python ecosystem) - containerized Postgres for tests.
- `pg_tmp` / ephemeral Postgres scripts - fast throwaway clusters.
- Docker/Postgres images - container runtime, not in-process embedded wheel.
- `pg_upgrade` (PostgreSQL core) - major-version upgrade tool.
- `pg_basebackup` / PITR / WAL archiving (PostgreSQL core) - backup/restore primitives.
- `pgvector`, `pg_trgm`, `PostGIS`, Apache AGE, pg_cron - extension prior art shipped/bundled.

## Patents / claims hygiene
- No patent search was performed by this automated run.
- Novelty claims in PFCT should be treated as unverified unless backed by a dated patent/product search record.
- Before external novelty claims: run a dated search (Google Patents / USPTO / Espacenet) and append results here.

## Notes
- Keep this file with the idea/spec so later readers can evaluate what was already known.
