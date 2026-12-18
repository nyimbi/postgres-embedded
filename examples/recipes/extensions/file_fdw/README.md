# file_fdw

<!-- --8<-- [start:body] -->
Query a CSV file on the database server as a table.

## What it is

`file_fdw` is a foreign data wrapper. It lets you declare a table whose rows
come from a file on the server's disk. A foreign table has no storage of its
own. Each query opens the file, parses it into the declared columns, and
returns the rows.

## When to use it

Use it for a file that another job writes on a schedule, such as a bank
statement, a vendor feed, or a nightly export. Use it when a `COPY` step is not
wanted and you need the current contents of the file on each query. If the
data is large or you query it often, load it into a real table with `COPY`
and index it there. A foreign table has no indexes.

## What the recipe does

1. Creates the extension, which provides the `file_fdw` wrapper.
2. Writes a three-row CSV file into the server's data directory.
3. Creates a server object `feeds` that uses the wrapper, and a foreign table
   `feed` with typed columns. The options give the file path, the CSV format,
   and a header row to skip.
4. Counts the rows and sums `amount`. The result is three rows that total
   `114.75`. The `assert` fails if either value differs.
5. Deletes the file in a `finally` block, so it is removed even when an
   assertion fails.

## Things to know

- The file is read on every query. Replacing the file changes the next result
  with no reload. The recipe does not test this, but a manual check of the same
  setup showed the row count go from 1 to 2 after a second line was added.
- Setting the `filename` option needs superuser or membership in the
  `pg_read_server_files` role. A role without either gets
  "Only roles with privileges of the pg_read_server_files role may set this
  option". This check happens when the foreign table is created, not when it is
  queried.
- The server process must be able to read the file. The path must be absolute.
- A value that does not convert to its column type, such as text in an `int`
  column, makes the query fail.
- The file is on the database server, not on the client machine. A `\copy`
  command in psql reads the client's file instead.

## Run it

```bash
pytest tests/test_extension_recipes.py -k file_fdw
```

## Further reading

[PostgreSQL manual: file_fdw](https://www.postgresql.org/docs/18/file-fdw.html)
<!-- --8<-- [end:body] -->
