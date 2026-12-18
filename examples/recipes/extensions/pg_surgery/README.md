# pg_surgery

<!-- --8<-- [start:body] -->
Freeze or remove individual tuples in a damaged table.

## What it is

`pg_surgery` is a contrib module with two functions, `heap_force_freeze` and
`heap_force_kill`. Each takes a table and an array of tuple identifiers (ctids),
which are `(page, offset)` locations, and changes only those tuples. Freezing
marks a tuple as frozen, so VACUUM stops checking it. Killing marks a tuple dead
without checking its contents.

## When to use it

Use it as a last resort. The case is a VACUUM that stops on a corrupt heap page,
where no backup holds the rows. Run it against a copy of the table, never against
the only copy, because a killed tuple cannot be recovered.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `orders`, a healthy table of five rows.
3. Looks up the ctid of row 1 with a small helper, then freezes that tuple with
   `heap_force_freeze`. Row 1 stays in the table.
4. Looks up the ctid of row 3 and kills that tuple with `heap_force_kill`.
5. Asserts that the remaining ids are 1, 2, 4 and 5. Row 3 is gone, and the freeze
   did not remove row 1.

## Things to know

- The recipe runs on a table with no damage. The functions act on working rows
  so the effect is easy to check. Real use targets rows on a page that VACUUM
  cannot read.
- The ctid is found with a query on the table, because the functions address rows
  by location and not by primary key.
- `heap_force_kill` cannot be undone. That is the reason the module's guidance
  says to run it on a copy.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_surgery
```

## Further reading

[PostgreSQL manual: pg_surgery](https://www.postgresql.org/docs/18/pgsurgery.html)
<!-- --8<-- [end:body] -->
