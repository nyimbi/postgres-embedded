# bloom

<!-- --8<-- [start:body] -->
Bloom signature index for equality filters across many columns.

## What it is

`bloom` is a contrib index type. It stores a short signature for each row,
built from hashes of the column values. A query compares signatures to find the
rows that could match, and PostgreSQL then checks those candidates against the
table. A bloom index is lossy: it can return candidates that do not match, but
the recheck keeps every result exact. Bloom indexes support only equality tests.

## When to use it

Use it on wide tables that are filtered by any combination of equality tests on
several columns, where one B-tree per column would take too much space. One
bloom index serves any subset of its columns.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `events`, a table of 20000 rows with four integer columns. The
   values repeat on different cycles, so the filters have known answers. It
   builds one bloom index over the four columns, sets the signature length to
   80 bits, and runs `analyze`.
3. Counts the rows where `a = 5` and `c = 3`. The query uses two of the four
   indexed columns. The assert compares the count with the same rule applied in
   Python.
4. Turns off sequential scans for the session and asks for the plan of a query
   on `b` and `d`. The assert checks that the plan names `events_bloom`, which
   shows the planner chose the index.

## Things to know

- The index is lossy, but the results are exact because PostgreSQL rechecks
  every candidate row against the table.
- The signature length and the bits per column trade index size against false
  positives. This recipe uses 80 bits in total, with 2 bits for `a` and `b`,
  and 4 bits for `c` and `d`.
- `set enable_seqscan = off` makes the planner avoid sequential scans in that
  session. It is a test device that forces the plan to show the index. Do not
  use it in production.
- `explain (costs off)` prints the plan without cost numbers, so the output
  does not change with the planner's estimates.

## Run it

```bash
pytest tests/test_extension_recipes.py -k bloom
```

## Further reading

[PostgreSQL manual: bloom](https://www.postgresql.org/docs/18/bloom.html)
<!-- --8<-- [end:body] -->
