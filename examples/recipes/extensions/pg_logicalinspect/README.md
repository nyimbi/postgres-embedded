# pg_logicalinspect

<!-- --8<-- [start:body] -->
Inspect the snapshot files behind logical decoding.

## What it is

`pg_logicalinspect` is a contrib module. It adds two functions,
`pg_get_logical_snapshot_meta` and `pg_get_logical_snapshot_info`, that read
the snapshot files a logical replication slot keeps under
`pg_logical/snapshots`. The recipe uses `pg_get_logical_snapshot_meta`, which
takes a snapshot file name (such as `0-1B2BC68.snap`, not a path) and returns the
file's `version`.

## When to use it

Use it when a logical replication slot stops advancing and you want to see the
snapshot state the decoder rebuilt from disk. Snapshot files are written only
when `wal_level` is `logical`, so this is a diagnostic for servers that already
run logical replication.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Checks that both snapshot functions exist. The check matches names by prefix,
   so a missing function fails the assertion.
3. Asserts that `wal_level` is `logical`. The recipe sets `CONFIG = {'wal_level':
   'logical'}`, and the test harness starts a server with that setting for it.
4. Creates a slot with the `test_decoding` plugin, creates a table, inserts a row,
   runs a checkpoint, decodes with `pg_logical_slot_get_changes`, inserts a second
   row and decodes again. It then asserts that a `.snap` file exists under
   `pg_logical/snapshots`.
5. Calls `pg_get_logical_snapshot_meta` on the newest file and asserts that its
   `version` is 1 or higher.
6. Drops the slot in a `finally` block, so the slot is removed even when an
   assertion fails.

Step 2 proves that both functions are installed. Steps 4 and 5 prove that decoding
writes a snapshot file and that the extension can read it.

## Things to know

- The default `wal_level` is `replica`. Creating a slot alone left no `.snap` file
  on a fresh logical server in a test run; the file appeared once the slot had
  decoded changes, so the recipe makes and decodes changes first.
- The functions take the bare file name. Passing `pg_logical/snapshots/<name>`
  fails with "invalid snapshot file name".
- The slot is dropped in a `finally` block. A slot that stays behind holds WAL on
  disk, because it still needs that WAL to decode changes.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_logicalinspect
```

## Further reading

[PostgreSQL manual: pg_logicalinspect](https://www.postgresql.org/docs/18/pglogicalinspect.html)
<!-- --8<-- [end:body] -->
