# pg_visibility

<!-- --8<-- [start:body] -->
Inspect the visibility map of a table.

## What it is

`pg_visibility` is a contrib module. The visibility map keeps two bits for each
page of a table: all-visible, meaning every tuple on the page is visible to all
transactions, and all-frozen, meaning every tuple is frozen. VACUUM sets the
bits, and a write to the page clears them. The module's functions read the map,
including `pg_visibility_map_summary`, which counts the pages with each bit.

## When to use it

Use it to confirm that VACUUM has marked a table's pages. Index-only scans can
skip heap fetches for all-visible pages, so a table with few such pages gets
fewer benefits from them. This is a diagnostic. A page that is not all-visible
is not a fault. It needs a vacuum.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `sensor_log`, a table of 2000 rows, and runs `vacuum (freeze)` on it.
3. Reads the all-visible and all-frozen page counts from
   `pg_visibility_map_summary`.
4. Reads `relpages` from `pg_class`, the page count that VACUUM and ANALYZE last
   recorded.
5. Asserts that the table has pages, and that both counts equal that number.

## Things to know

- The table is never written after the vacuum, so no page loses its bits. A write
  to any page clears its bits until the next vacuum.
- `relpages` is an estimate, refreshed by VACUUM and ANALYZE. The recipe compares
  the map against it because the table was vacuumed just before the check.
- VACUUM FREEZE sets the all-frozen bit as well as all-visible. A plain VACUUM
  sets only all-visible.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_visibility
```

## Further reading

[PostgreSQL manual: pg_visibility](https://www.postgresql.org/docs/18/pgvisibility.html)
<!-- --8<-- [end:body] -->
