# insert_username

<!-- --8<-- [start:body] -->
Record the inserting database user in a column.

## What it is

`insert_username` provides a trigger function. Attached to a table as a
`BEFORE INSERT` trigger, it writes the current database user name into a column
named in the trigger's argument. The application does not set the column, and
it cannot make the column hold a different name.

## When to use it

Use it for audit columns such as `created_by` on tables that several
application roles or services write to. The record then shows which database
role did the insert, without each application passing its user along. If the
application connects as one shared role, the column records that role, not the
end user.

## What the recipe does

1. Creates the extension, which provides the `insert_username` function.
2. Creates an `audit_log` table with an `id`, an `event` and a `created_by`
   column. It attaches the trigger to the table and inserts one row that sets
   only `event`.
3. Reads back `created_by` and compares it with `current_user`. The values
   must match.

The `assert` fails if the trigger did not fill the column with the current
user name.

## Things to know

- The trigger overwrites the column on every insert. A value supplied in the
  insert statement is replaced. A manual check of this setup inserted the value
  `forged` and got `postgres` back. The recipe itself does not test this.
- The name recorded is `current_user`, the same value that `current_user` returns
  in the session. The recipe runs as the server's superuser, so the name is
  `postgres`.
- The trigger is per table. Each audit table needs its own trigger.
- The argument is the column name as a string, for example
  `insert_username('created_by')`.

## Run it

```bash
pytest tests/test_extension_recipes.py -k insert_username
```

## Further reading

[PostgreSQL manual: insert_username (in the spi module)](https://www.postgresql.org/docs/18/contrib-spi.html)
<!-- --8<-- [end:body] -->
