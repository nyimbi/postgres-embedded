# intagg

<!-- --8<-- [start:body] -->
Integer aggregates and array enumeration (legacy helpers).

## What it is

`intagg` provides two functions for `int4` values. `int_array_aggregate` is an
aggregate that collects the values in each group into an array. `int_array_enum`
does the reverse: it takes an `int4` array and returns its elements as rows.
Both predate the built-in `array_agg` and `unnest`, which cover the same work.

## When to use it

Use it only to keep existing schemas, views, or queries working when they call
these functions. New code should use `array_agg` and `unnest`, which work on
every type and are part of core PostgreSQL.

## What the recipe does

1. Creates the extension.
2. Creates a `visits` table with four rows. Two of the rows are visits to
   `home` by user 1.
3. Runs `int_array_aggregate(user_id)` grouped by page. The result keeps
   duplicates, so `home` holds `1, 1, 2`. The recipe sorts each array before
   comparing, since element order is not guaranteed.
4. Runs `int_array_enum('{7,8,9}'::int4[])` and checks that it returns the rows
   7, 8 and 9.

Each check sits in an `assert`. The recipe returns the grouped result.

## Things to know

- Both functions work on `int4` only. Calling `int_array_aggregate` on an
  `int8` value fails with "No function matches the given name and argument
  types". Use `array_agg` for other types.
- `int_array_aggregate` keeps duplicate values. If you want distinct users per
  page, use `array_agg(distinct ...)` in new code.
- The order of an aggregate's output is not guaranteed. Add an `ORDER BY` inside
  the aggregate when order matters, or sort in the application as the recipe does.

## Run it

```bash
pytest tests/test_extension_recipes.py -k intagg
```

## Further reading

[PostgreSQL manual: intagg](https://www.postgresql.org/docs/18/intagg.html)
<!-- --8<-- [end:body] -->
