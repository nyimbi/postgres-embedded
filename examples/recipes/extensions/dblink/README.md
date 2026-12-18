# dblink

<!-- --8<-- [start:body] -->
Runs SQL on another PostgreSQL database from inside a query.

## What it is

`dblink` is a contrib module. It opens a connection to another PostgreSQL
database, runs a statement there, and returns the result as rows. `dblink_exec`
runs a statement without returning rows. Each call opens its own connection.

## When to use it

Use it for one-off reads and writes across databases, such as in a migration or
a reporting job, where a foreign data wrapper is more setup than the task needs.
Keep calls out of hot paths, because each call pays for a new connection.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Gets the connection string for that database and creates `audit_log`. The
   "remote" is the same server, so the connection loops back to it.
3. Calls `dblink_exec` to insert a row. The call returns the command status,
   such as `INSERT 0 1`, which the recipe does not check.
4. Calls `dblink` to count the rows in `audit_log` over a second connection, and
   asserts that the count is 1.

## Things to know

- The loopback is for the recipe only. Any reachable PostgreSQL server works as
  the target, given a connection string.
- `dblink_exec` runs on its own connection and commits there. The write is not
  part of the calling transaction, so a rollback of the caller does not undo it.
- The `dblink` function returns a generic record, so the query declares its
  column with `as t(n bigint)`.
- The connection string is passed as a psql variable (`:'uri'`), which psql
  quotes as a SQL literal.

## Run it

```bash
pytest tests/test_extension_recipes.py -k dblink
```

## Further reading

[PostgreSQL manual: dblink](https://www.postgresql.org/docs/18/dblink.html)
<!-- --8<-- [end:body] -->
