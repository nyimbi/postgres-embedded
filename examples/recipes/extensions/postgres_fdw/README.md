# postgres_fdw

<!-- --8<-- [start:body] -->
Query tables on another PostgreSQL server as if they were local.

## What it is

`postgres_fdw` is a foreign data wrapper. You name a remote server, map a local
role to a remote login, and create a foreign table that points at a table on that
server. A query on the foreign table runs on the remote server, and the rows come
back to the local session.

## When to use it

Use it when a reporting schema needs live access to tables in another database,
such as an operational database or a sibling service. Filters and aggregates are
sent to the remote server, so only the result crosses the network.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Reads the connection settings with `pg.env(database)`. These are the host, port
   and user the server itself uses.
3. Creates a `remote_side` schema with an `invoices` table of 20 rows. It then
   creates a foreign server `loopback`, a user mapping for the current user, and a
   foreign table `invoices_remote` that points at `remote_side.invoices`.
4. Counts and sums the foreign rows where `id > 10`, and asserts that there are 10
   rows with a total of 1550.

## Things to know

- The "remote" server is this same server. The foreign server points at the recipe's
  own database, so the query opens a second connection to it. That lets the recipe
  run without a second server.
- The WHERE clause and the aggregates run on the remote side. `EXPLAIN VERBOSE` on
  the recipe's query shows `Remote SQL: SELECT count(*), sum(amount) FROM
  remote_side.invoices WHERE ((id > 10))`.
- A non-superuser must supply a password in the user mapping, and the remote server
  must ask for it. The recipe runs as a superuser, so it does not need one.
- PostgreSQL does not check the foreign table's columns against the remote table
  when you create it. A mismatch shows up when a query runs.

## Run it

```bash
pytest tests/test_extension_recipes.py -k postgres_fdw
```

## Further reading

[PostgreSQL manual: postgres_fdw](https://www.postgresql.org/docs/18/postgres-fdw.html)
<!-- --8<-- [end:body] -->
