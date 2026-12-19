# src-pg-checksums
- title: PostgreSQL documentation: pg_checksums
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgchecksums.html
- fetched: 2026-12-18
- sha256: 81b92b536e49254e2e2bde4fe02d1888cbe6d4402ad30486b996c3902ab10a01
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'When using a replication setup with tool' in the stored markdown"
- locator: "passage starting 'When using a replication setup with tool' in the stored markdown"

## Passage 1
- locator: "passage starting 'When using a replication setup with tool' in the stored markdown"

> When using a replication setup with tools which perform direct copies of relation file blocks (for example pg_rewind), enabling or disabling checksums can lead to page corruptions in the shape of incorrect checksums if the operation is not done consistently across all nodes. When enabling or disabling checksums in a replication setup, it is thus recommended to stop all the clusters before switching them all consistently. Destroying all standbys, performing the operation on the primary and finally recreating the standbys from scratch is also safe.

## Passage 2
- locator: "passage starting 'pg_checksums checks, enables or disables' in the stored markdown"

> pg_checksums checks, enables or disables data checksums in a PostgreSQL cluster. The server must be shut down cleanly before running pg_checksums. See Section 28.2 for further details on data checksums. When verifying checksums, the exit status is zero if there are no checksum errors, and nonzero if at least one checksum failure is detected. When enabling or disabling checksums, the exit status is nonzero if the operation failed.

## Passage 3
- locator: "passage starting 'If pg_checksums is aborted or killed whi' in the stored markdown"

> If pg_checksums is aborted or killed while enabling or disabling checksums, the cluster's data checksum configuration remains unchanged, and pg_checksums can be re-run to perform the same operation.

## Claim

pg_checksums enables, disables and verifies data page checksums in an offline cluster.

## Stop

Nothing about online verification (that is amcheck).
