# pgstattuple

<!-- --8<-- [start:body] -->
Measure live, dead and free space in a table.

## What it is

`pgstattuple(name)` reads a table page by page and returns counts of what is
stored in it: live tuples (rows still visible), dead tuples (old row versions left
behind by `UPDATE` and `DELETE`) and free space. These numbers show bloat directly,
where planner statistics only estimate it.

## When to use it

Use it to decide whether a table needs a `VACUUM`, or a rewrite if vacuuming does
not reclaim enough. The function reads the whole table, so run it on demand. Do not
run it on a schedule against a large table.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `orders`, inserts 500 rows and deletes the first 200. The deleted rows
   stay on disk as dead tuples until a `VACUUM` removes them.
3. Calls `pgstattuple('orders')` and asserts that 300 live tuples remain and that
   the dead tuple count is above zero.
4. Runs `VACUUM orders`, calls `pgstattuple` again, and asserts that 300 live tuples
   remain and that no dead tuples are left.

## Things to know

- `DELETE` does not remove the row from the table file. It marks the row dead, and
  `VACUUM` makes that space reusable. A plain `VACUUM` does not necessarily shrink
  the file on disk.
- The function returns more columns than the recipe uses, including free space and
  percentages. The recipe reads only the two counts it asserts on.
- The table name is passed as text in the function call. The recipe uses `'orders'`
  in a Python string, so the backslash escapes are Python quoting and the SQL that
  runs is `pgstattuple('orders')`.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pgstattuple
```

## Further reading

[PostgreSQL manual: pgstattuple](https://www.postgresql.org/docs/18/pgstattuple.html)
<!-- --8<-- [end:body] -->
