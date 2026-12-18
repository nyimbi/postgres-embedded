# plpgsql

<!-- --8<-- [start:body] -->
Procedural SQL with loops and exception handlers.

## What it is

PL/pgSQL is PostgreSQL's procedural language. It adds variables, loops, conditionals
and exception handling to SQL functions. A PL/pgSQL function runs inside the server,
close to the data, and can be called from any SQL statement.

## When to use it

Use it for logic that is awkward as a single SQL statement: row-by-row checks,
batching work, or a step that may fail and should be counted rather than abort the
whole call. When one SQL statement does the job, write that instead.

## What the recipe does

1. Calls `create_extension('plpgsql')`. PostgreSQL installs `plpgsql` in every new
   database, so the call does nothing. It is safe because `create_extension` is
   idempotent by default.
2. Creates the function `count_bad_divisors(int[])`. It loops over the array and,
   for each element, runs `perform 100 / d` inside its own `begin ... exception`
   block. A division by zero is caught, the counter goes up by one, and the loop
   continues. Any other error stops the function.
3. Calls the function with `[5, 0, 2, 0, 0]` and asserts that it returns 3, the
   number of zeros.

## Things to know

- `perform` runs a query and discards its result. PL/pgSQL has no bare expression
  statement, so `perform` is how the division is evaluated for its effect.
- An inner block with an `exception` clause runs in a subtransaction. That costs
  time, so wrapping every row of a large table this way needs measuring first.
- The handler catches only `division_by_zero`. Other errors are not caught.
- The function stays in the recipe's database after the recipe finishes. The
  database is thrown away along with the server.

## Run it

```bash
pytest tests/test_extension_recipes.py -k plpgsql
```

## Further reading

[PostgreSQL manual: PL/pgSQL](https://www.postgresql.org/docs/18/plpgsql.html)
<!-- --8<-- [end:body] -->
