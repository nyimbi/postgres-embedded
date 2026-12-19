# src-pg-progress-reporting

- title: PostgreSQL documentation: Progress Reporting
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/progress-reporting.html
- fetched: 2026-12-18
- sha256: 2e8e4bb92795391fd89fc58fe11d8efaa1e9050e7028727b2309035d6bcd3728
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'The command is preparing to begin scanni' in the stored markdown"

> The command is preparing to begin scanning the heap. This phase is expected to be very brief, except for `REPACK CONCURRENTLY` , where it also covers enabling logical decoding and then initializing it. Enabling has nothing to do if effective_wal_level is already `logical` ; otherwise it waits for all processes to acknowledge that they started writing the additional WAL information that logical decoding requires. Initializing then waits for the transactions that have been assigned a transaction ID to end, including ones that started while this wait was in progress, so this phase can last longer than the longest transaction running when the command started. This includes any other `REPACK CONCURRENTLY` , which holds a transaction ID until it finishes. |

## Passage 2
- locator: "passage starting '`VACUUM` is currently vacuuming the heap' in the stored markdown"

> `VACUUM` is currently vacuuming the heap. Vacuuming the heap is distinct from scanning the heap, and occurs after each instance of vacuuming indexes. If `heap_blks_scanned` is less than `heap_blks_total` , the system will return to scanning the heap after this phase is completed; otherwise, it will begin cleaning up indexes after this phase is completed. |

## Claim

pg_stat_progress_create_index reports a build's phase and tuples done, per backend.

## Stop

Nothing about lock waits (another view).
