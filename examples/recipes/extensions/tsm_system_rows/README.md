# tsm_system_rows

<!-- --8<-- [start:body] -->
Take a random sample of an exact number of rows with `TABLESAMPLE SYSTEM_ROWS`.

## What it is

`tsm_system_rows` adds the `system_rows` sampling method for `TABLESAMPLE`.
You give it a row count, and it returns that many rows. It picks whole pages
of the table at random and takes rows from them until it has enough.

## When to use it

Use it to pull a fixed number of rows for previews, profiling or test data,
where `TABLESAMPLE SYSTEM(percent)` would give a count you cannot predict. Do
not use it for unbiased statistics. Because it reads whole pages, the rows
cluster by page.

## What the recipe does

1. Loads the extension, which registers the `system_rows` sampling method.
2. Creates `readings` with 20000 rows. The `sensor` column is there to give the
   table a second column. The sample reads only `id`.
3. Asks for 100 rows with `tablesample system_rows(100)`.
4. Checks that the sample has 100 rows and that all 100 ids are distinct.

Each check ends in an `assert`, so the recipe fails loudly if the count is
wrong or an id repeats.

## Things to know

- The rows cluster by page. In a test run, all 100 sampled rows came from one
  heap page, and the table has 89 heap pages. A sample of this kind is fine for
  a preview but biases any statistic.
- The argument is a row count, so the sample size does not depend on the size
  of the table. `SYSTEM(percent)` works the other way round.
- The distinct check passes, so no id repeats in this sample. It is the only
  check on uniqueness.

## Run it

```bash
pytest tests/test_extension_recipes.py -k tsm_system_rows
```

## Further reading

[PostgreSQL manual: tsm_system_rows](https://www.postgresql.org/docs/18/tsm-system-rows.html)
<!-- --8<-- [end:body] -->
