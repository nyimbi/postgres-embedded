# src-pg-wal-config

- title: PostgreSQL documentation: WAL Configuration
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/wal-configuration.html
- fetched: 2026-12-18
- sha256: ca67a22f10e37f6527898dd3b526cfb146c4089e64b5fe6a2b19408646460e75
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'max_wal_size' selected from the stored markdown (passage 1)"

> the second. A restartpoint is triggered by schedule when a checkpoint record is reached if at least checkpoint_timeout seconds have passed since the last performed restartpoint or when the previous attempt to perform the restartpoint has failed. In the last case, the next restartpoint will be scheduled in 15 seconds. A restartpoint is triggered by request due to similar reasons like checkpoint but mostly if WAL size is about to exceed max_wal_size However, because of limitations on when a restartpoint can be performed, `max_wal_size`

## Passage 2
- locator: "keyword 'max_wal_size' selected from the stored markdown (passage 2)"

> The server's checkpointer process automatically performs a checkpoint every so often. A checkpoint is begun every checkpoint_timeout seconds, or if max_wal_size is about to be exceeded, whichever comes first. The default settings are 5 minutes and 1 GB, respectively. If no WAL has been written since the previous checkpoint, new checkpoints will be skipped even if `checkpoint_timeout`

## Claim

PostgreSQL's checkpointer bounds WAL size: a checkpoint runs every checkpoint_timeout or when max_wal_size is about to be exceeded.

## Stop

Nothing about disk-capacity planning or archiving commands.
