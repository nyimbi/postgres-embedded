# moddatetime

<!-- --8<-- [start:body] -->
Stamp a column with the time of each update.

## What it is

`moddatetime` provides a trigger function of the same name. Attached to a table
as a before-update trigger, with the column name as its argument, it writes the
current timestamp into that column on every update to the row.

## When to use it

Use it for `updated_at` columns. The database sets the column on every update,
so no client has to remember to set it.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `articles`, where `updated_at` defaults to 1 January 2000 UTC. That
   fixed old date makes a changed value easy to recognise. The recipe adds a
   before-update trigger that calls `moddatetime('updated_at')` on each row. It
   inserts one article with the body `draft`, then updates the body to
   `published`.
3. Reads the row back and checks that the body is `published` and that
   `updated_at` is later than the fixed 2000 date. The comparison uses that date,
   not the clock, so the result does not depend on when the test runs.

Each check ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- The trigger fires on `UPDATE` only. An insert takes whatever the column
  default gives it.

## Run it

```bash
pytest tests/test_extension_recipes.py -k moddatetime
```

## Further reading

[PostgreSQL manual: moddatetime](https://www.postgresql.org/docs/18/contrib-spi.html#CONTRIB-SPI-MODDATETIME)
<!-- --8<-- [end:body] -->
