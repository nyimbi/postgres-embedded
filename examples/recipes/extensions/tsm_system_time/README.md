# tsm_system_time

<!-- --8<-- [start:body] -->
Take a time-boxed sample with `TABLESAMPLE SYSTEM_TIME`.

## What it is

`tsm_system_time` adds the `system_time` sampling method for `TABLESAMPLE`.
Its argument is a time budget in milliseconds. The sampler reads pages until
the budget runs out and returns the rows it has read.

## When to use it

Use it when a query must return within a time budget and a partial answer is
acceptable, such as a dashboard estimate over a large table. The count it
returns is an estimate, not an exact figure.

## What the recipe does

1. Loads the extension, which registers the `system_time` sampling method.
2. Creates `readings` with 20000 rows in a single `id` column.
3. Counts all rows. The total is the upper bound for the sample.
4. Samples with a 50 millisecond budget, `tablesample system_time(50)`.
5. Checks that the sample count lies between 0 and the total.

Each check ends in an `assert`, so the recipe fails loudly if the count is out
of range.

## Things to know

- The count depends on how fast the machine reads pages, so the same query can
  return different counts on different runs.
- In a test run the 50 millisecond sample returned all 20000 rows. A budget of
  0 returned no rows.
- The assertion only checks the bounds. It passes for any count from 0 to the
  total, which is every result the method can give.

## Run it

```bash
pytest tests/test_extension_recipes.py -k tsm_system_time
```

## Further reading

[PostgreSQL manual: tsm_system_time](https://www.postgresql.org/docs/18/tsm-system-time.html)
<!-- --8<-- [end:body] -->
