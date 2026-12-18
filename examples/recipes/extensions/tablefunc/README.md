# tablefunc

<!-- --8<-- [start:body] -->
Pivot long-format rows into a wide report with `crosstab`.

## What it is

`tablefunc` provides table-returning functions. The main one, `crosstab`,
takes rows shaped as (row name, category, value) and returns one row per row
name, with one column per category. The extension also has other table
functions, such as `connectby`, which the recipe does not use.

## When to use it

Use it for reports that pivot categories into columns, such as one row per
region with a column per quarter. Without it, you write a `CASE` expression
for every column. The output column list is fixed in the query, so it has to
match the categories in the data.

## What the recipe does

1. Loads the extension into the recipe's own database.
2. Creates `sales` in long format, one row per region and quarter. North has
   sales in q1 and q2. South has sales in q1, q2 and q3.
3. Runs `crosstab` with two SQL strings. The first yields the rows, the second
   yields the category values that become the columns. The `as report(...)`
   list names and types the output columns.
4. Checks the report. North has no q3 sale, so its q3 cell is `NULL`, which
   Python reads as `None`.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- The first query must be ordered by row name, then by category. In a test run
  with the same data unsorted, each region appeared on several output rows and
  most cells were `NULL`.
- The second query sets the column order. The recipe orders it by quarter name,
  so the columns come out as q1, q2, q3.
- The `as report(...)` list has to match the categories. A new quarter in the
  data needs a new column in that list.
- Missing combinations come back as `NULL`, not as zero.

## Run it

```bash
pytest tests/test_extension_recipes.py -k tablefunc
```

## Further reading

[PostgreSQL manual: tablefunc](https://www.postgresql.org/docs/18/tablefunc.html)
<!-- --8<-- [end:body] -->
