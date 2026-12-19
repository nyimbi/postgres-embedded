# src-pg-wal-config
- title: PostgreSQL documentation: WAL Configuration
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/wal-configuration.html
- fetched: 2026-12-18
- sha256: ca67a22f10e37f6527898dd3b526cfb146c4089e64b5fe6a2b19408646460e75
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'the second. A restartpoint is triggered ' in the stored markdown"
- locator: "passage starting 'the second. A restartpoint is triggered ' in the stored markdown"

## Passage 1
- locator: "passage starting 'the second. A restartpoint is triggered ' in the stored markdown"

> the second. A restartpoint is triggered by schedule when a checkpoint record is reached if at least checkpoint_timeout seconds have passed since the last performed restartpoint or when the previous attempt to perform the restartpoint has failed. In the last case, the next restartpoint will be scheduled in 15 seconds. A restartpoint is triggered by request due to similar reasons like checkpoint but mostly if WAL size is about to exceed max_wal_size However, because of limitations on when a restartpoint can be performed, `max_wal_size`

## Passage 2
- locator: "passage starting "The server's checkpointer process automa" in the stored markdown"

> The server's checkpointer process automatically performs a checkpoint every so often. A checkpoint is begun every checkpoint_timeout seconds, or if max_wal_size is about to be exceeded, whichever comes first. The default settings are 5 minutes and 1 GB, respectively. If no WAL has been written since the previous checkpoint, new checkpoints will be skipped even if `checkpoint_timeout`

## Passage 3
- locator: "passage starting 'is exceeded, whichever is sooner. With t' in the stored markdown"

> is exceeded, whichever is sooner. With the default value of 0.9, PostgreSQL can be expected to complete each checkpoint a bit before the next scheduled checkpoint (at around 90% of the last checkpoint's duration). This spreads out the I/O as much as possible so that the checkpoint I/O load is consistent throughout the checkpoint interval. The disadvantage of this is that prolonging checkpoints affects recovery time, because more WAL segments will need to be kept around for possible use in recovery. A user concerned about the amount of time required to recover might wish to reduce `checkpoint_timeout`

## Claim

PostgreSQL's checkpointer bounds WAL size: a checkpoint runs every checkpoint_timeout or when max_wal_size is about to be exceeded.

## Stop

Nothing about disk-capacity planning or archiving commands.
