# pg_stat_statements

<!-- --8<-- [start:body] -->
Count calls and time spent per normalized query.

## What it is

`pg_stat_statements` is a contrib module. It keeps a view, also called
`pg_stat_statements`, with one row per normalized query. Constants in a
statement are replaced by parameters such as `$1`, so one query shape is one
row, with counters for calls, total time, rows returned and buffer use.

## When to use it

Use it to find which statements dominate a workload. Sort by total time to find
the expensive ones, or by calls to find chatty code paths. It is usually the
first tool to open when a database is slow.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `probe_events`, a table of 50 rows.
3. Runs one query shape three times with different constants, 10, 20 and 30.
4. Reads `calls` from the view, for rows in this database whose text starts with
   `select count(*) from probe_events`.
5. Asserts that the calls add up to at least 3.

## Things to know

- The extension must be preloaded. The recipe declares that with `PRELOAD`. On a
  server without the preload, reading the view fails with "must be loaded via
  shared_preload_libraries".
- The three executions appear as one row whose text is
  `select count(*) from probe_events where id > $1`, with 3 calls. The constants
  do not split the row.
- The view covers the whole server, not one database. The recipe filters by
  `dbid`, and asserts at least 3 calls, so calls from other runs would not fail it.
- The counters accumulate until they are reset. The recipe does not reset them.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_stat_statements
```

## Further reading

[PostgreSQL manual: pg_stat_statements](https://www.postgresql.org/docs/18/pgstatstatements.html)
<!-- --8<-- [end:body] -->
