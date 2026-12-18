# hypopg

<!-- --8<-- [start:body] -->
Hypothetical indexes that only the planner sees.

## What it is

`hypopg` lets you create an index in your session that the planner can use in
its plans but that is never built. A hypothetical index has no storage and no
data, so it costs almost nothing to create. It lasts until the session ends or
you drop it.

This is a third-party extension, maintained as the HypoPG project. It is
bundled with this build.

## When to use it

Use it to answer "would this index help?" before you build it on a large
table. A build can take minutes or hours and needs disk space, so checking the
plan first saves that work. Read the plan as an estimate. It shows the cost the
planner assigns, not a measured run time.

## What the recipe does

1. Creates the extension.
2. Creates a `readings` table with 200,000 rows across 1,000 sensors and runs
   `ANALYZE` so the planner has statistics.
3. In one psql session, it creates a hypothetical index on `sensor_id`, runs
   `EXPLAIN` on a query for one sensor, resets the hypothetical indexes, and
   counts what is left.
4. Checks that the index name appears in the plan, which means the planner
   chose it. It also checks that the count after the reset is 0.

The function returns the plan lines.

## Things to know

- Hypothetical indexes exist only in the session that created them. A second
  connection does not see them.
- `EXPLAIN` without `ANALYZE` is what makes the planner consider them. An
  `EXPLAIN ANALYZE` runs the query, and the real plan uses only real indexes.
- In this run the planner chose a bitmap index scan on the hypothetical index,
  not a plain index scan. The choice depends on the estimated row count.
- The recipe reads the output by line position. The first line is the index
  name, the last is the count, and the lines between are the plan.

## Run it

```bash
pytest tests/test_extension_recipes.py -k hypopg
```

## Further reading

[HypoPG on GitHub](https://github.com/HypoPG/hypopg)
<!-- --8<-- [end:body] -->
