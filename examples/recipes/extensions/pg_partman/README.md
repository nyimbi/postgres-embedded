# pg_partman

<!-- --8<-- [start:body] -->
Create and maintain time or id based partitions.

## What it is

`pg_partman` is a third-party extension from the pgpartman project. It manages
the child tables of a partitioned table. You give it a parent table, a control
column and an interval, and `partman.create_parent` creates the child tables. It
also creates a default partition, which takes rows that fall outside every
premade range. Its `partman.run_maintenance()` function premakes future children
and applies retention.

## When to use it

Use it to turn a large append-only table into child tables that exist before
their rows arrive, so an insert never hits a missing partition. Run
`partman.run_maintenance()` on a schedule, often with pg_cron.

## What the recipe does

1. Creates the schema `partman`, then installs the extension into it. The schema
   has to exist first, because `create_extension` places the extension's objects
   in it.
2. Creates `public.events`, a table partitioned by range on `id`, and calls
   `partman.create_parent` to premake children every 1000 ids.
3. Counts the tables that inherit from `events` and asserts there are at least
   two. A run of this recipe made six: five ranges from 0 to 5000, plus the
   default partition.
4. Inserts two rows, with ids 1 and 1500.
5. Counts the rows through `events` and asserts there are two, so neither insert
   was lost.

## Things to know

- A run checked by hand put id 1 in `events_p0` and id 1500 in `events_p1000`.
  Neither landed in `events_default`.
- The recipe does not call `partman.run_maintenance()`. The children it checks
  are the ones created by `create_parent`, and no retention is applied.
- `create_parent` takes the interval as text. The value `'1000'` is in units of
  the control column, here the id.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_partman
```

## Further reading

[pg_partman project](https://github.com/pgpartman/pg_partman)
<!-- --8<-- [end:body] -->
