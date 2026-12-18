# pg_freespacemap

<!-- --8<-- [start:body] -->
Read the free space map for a table.

## What it is

`pg_freespacemap` provides `pg_freespace(regclass)`, which returns one row per
heap page of a table. Each row gives the block number and the free bytes that the
free space map records for that page. A second form takes a block number and
returns the value for that one page.

## When to use it

Use it to see how much room each page has left for new rows. The insert path uses
the same map to pick a page for a new row. It is a diagnostic: it can show whether
a table has space in its existing pages before it grows.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `events`, inserts 20 rows that each carry a 100-character payload, and
   runs `vacuum events`. The map is kept up to date by VACUUM, so the explicit
   vacuum makes it describe these rows before the recipe reads it.
3. Reads the map with `pg_freespace('events')`, ordered by block number.
4. Checks that the table is one page, and that the page reports some free bytes,
   but fewer than a full 8192-byte page. Twenty rows of about 130 bytes each fit
   on one page with room left over.

Each check ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- The map reflects the last VACUUM, or the last autovacuum run, so it can lag
  behind recent inserts and deletes.
- The map stores free space in coarse steps, so `avail` is an approximation of
  the free bytes on the page, not an exact count.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_freespacemap
```

## Further reading

[PostgreSQL manual: pg_freespacemap](https://www.postgresql.org/docs/18/pgfreespacemap.html)
<!-- --8<-- [end:body] -->
