# pg_walinspect

<!-- --8<-- [start:body] -->
Read write-ahead log records with SQL.

## What it is

PostgreSQL writes every change to a table, index or transaction to the write-ahead
log before it touches the data files. `pg_walinspect` adds SQL functions that
decode that log. `pg_get_wal_records_info(start, end)` returns one row per WAL
record between two log positions, with the subsystem that wrote the record
(`resource_manager`), the transaction ID and the record's length.

## When to use it

Use it to see what a statement or batch job writes to WAL, to estimate how much
WAL a job generates, or to look at replication traffic without shell access to
`pg_waldump`, the command-line decoder that ships with PostgreSQL.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `ledger`, then records the current WAL write position with
   `pg_current_wal_lsn()`. This is the start of the window. The table is created
   before the start is recorded, so its DDL is outside the window.
3. Inserts 100 rows, then records the end position.
4. Counts the WAL records between the two positions, grouped by
   `resource_manager`.
5. Asserts that at least one `Heap` record exists. Heap records are changes to
   table rows, so the insert must have written some. The failure message shows
   the whole count dictionary.

## Things to know

- By default only superusers and members of `pg_read_server_files` may call these
  functions. The embedded test server runs as a superuser, so the recipe needs no
  extra grant.
- A log position (LSN) is passed as text. The function signature takes `pg_lsn`,
  so PostgreSQL converts the quoted values.
- The window includes all WAL written between the two positions, including WAL from
  other sessions running at the same time. The counts are not limited to this
  recipe's own statements.
- The exact counts depend on the server version and on what else writes WAL, so
  the recipe asserts only that `Heap` records exist.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_walinspect
```

## Further reading

[PostgreSQL manual: pg_walinspect](https://www.postgresql.org/docs/18/pgwalinspect.html)
<!-- --8<-- [end:body] -->
