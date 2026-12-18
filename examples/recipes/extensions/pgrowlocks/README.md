# pgrowlocks

<!-- --8<-- [start:body] -->
See which rows are locked and by which backends.

## What it is

`pgrowlocks('table')` is a function that reads a table and returns one row for each
row that is currently locked. Each row gives the locked row's tuple ID
(`locked_row`), the lock modes on it (`modes`) and the process IDs of the backends
that hold the locks (`pids`).

## When to use it

Use it when a query is stuck behind a row lock and you need to know which rows are
locked, in which mode, and by which process. The function scans the table, so run it
on demand. Do not poll it on a large table.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `accounts` with three rows.
3. Starts a second `psql` process in the background. It runs a transaction that
   takes a `FOR UPDATE` lock on account 2, sleeps for three seconds with
   `pg_sleep(3)`, then commits. The recipe writes the script to the process's stdin
   and closes the pipe, so psql runs it.
4. Polls `pgrowlocks('accounts')` every 0.1 seconds for up to 30 seconds until the
   lock appears. Then it asserts that exactly one row is locked, that its mode is
   `For Update`, and that one backend holds it.
5. Waits for the background `psql` to finish and asserts that it exited with code 0.
   The `finally` block kills the process if an assertion failed first.

## Things to know

- The lock holder must be a separate session. A lock belongs to the transaction
  that took it, and the recipe reads the table from its own connection.
- The first poll may come before the holder has taken the lock, so the recipe loops
  until a row appears.
- The recipe takes at least three seconds, because the holder keeps the lock for
  the length of `pg_sleep(3)`.
- Mode names are the ones pgrowlocks prints. `FOR UPDATE` takes the mode named
  `For Update`.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pgrowlocks
```

## Further reading

[PostgreSQL manual: pgrowlocks](https://www.postgresql.org/docs/18/pgrowlocks.html)
<!-- --8<-- [end:body] -->
