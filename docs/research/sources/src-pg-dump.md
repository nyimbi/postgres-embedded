# src-pg-dump

- title: PostgreSQL documentation: pg_dump
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pgdump.html
- fetched: 2026-12-18
- sha256: e32c6017852df68d043b4336c1fc4bc5b21aa330495fcfcf12c81e78a6c05bd4
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'parallel' selected from the stored markdown (passage 1)"

> Requesting exclusive locks on database objects while running a parallel dump could cause the dump to fail. The reason is that the pg_dump leader process requests shared locks (ACCESS SHARE) on the objects that the worker processes are going to dump later in order to make sure that nobody deletes them and makes them go away while the dump is running. If another client then requests an exclusive lock on a table, that lock will not be granted but will be queued waiting for the shared lock of the leader process to be released. Consequently any other access to the table will not be granted either and will queue after the exclusive lock request. This includes the worker process trying to dump the table. Without any precautions this would be a classic deadlock situation. To detect this conflict, the pg_dump worker process requests another shared lock using the `NOWAIT`

## Passage 2
- locator: "keyword 'parallel' selected from the stored markdown (passage 2)"

> Run the dump in parallel by dumping * njobs* tables simultaneously. This option may reduce the time needed to perform the dump but it also increases the load on the database server. You can only use this option with the directory output format because this is the only output format where multiple processes can write their data at the same time.

## Claim

pg_dump can run jobs in parallel for the directory format and supports selective dumps.

## Stop

Nothing about restore-side options beyond what it names.
