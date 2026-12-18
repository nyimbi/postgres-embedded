# pg_buffercache

<!-- --8<-- [start:body] -->
See what is in PostgreSQL's shared buffer cache.

## What it is

`pg_buffercache` provides the view `pg_buffercache`, which has one row for each
shared buffer. Each row names the relation and block the buffer holds, and says
whether the buffer is dirty, which means it has changes not yet written to disk.

## When to use it

Use it to check whether a hot table is in `shared_buffers`, how much of it is
dirty, and how a large table competes with the rest of the working set for
buffers. Query it on demand. The view scans the whole buffer pool, so it is not
suited to a hot path.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `cached_rows`, a table of 1000 integers. Writing the table puts its
   pages through shared buffers.
3. Counts the buffers that hold `cached_rows`, and how many of them are dirty. A
   buffer belongs to the table when its `relfilenode` matches the table's file
   number from `pg_relation_filenode`, and its `reldatabase` matches the current
   database. The `relfilenode` alone is not unique across databases, so both
   columns are needed. `count(*) filter (where isdirty)` counts only the dirty
   buffers.
4. Checks that the table has at least one buffer in the cache, and that the dirty
   count is between zero and the total. The second check is a sanity check on the
   count. The recipe does not assert an exact dirty count, because checkpoints and
   the background writer change it over time.

Each check ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- The numbers describe the cache at the moment the query runs. Other sessions can
  change them between two queries.
- Shared buffers belong to the whole cluster, so the view shows buffers from every
  database. The recipe filters by database for that reason.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_buffercache
```

## Further reading

[PostgreSQL manual: pg_buffercache](https://www.postgresql.org/docs/18/pgbuffercache.html)
<!-- --8<-- [end:body] -->
