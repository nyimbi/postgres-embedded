# tcn

<!-- --8<-- [start:body] -->
Send a notification each time a row changes.

## What it is

`tcn` provides `triggered_change_notification()`, a trigger function. Attached
to a table, it sends a `NOTIFY` on the channel `tcn` for each row that is
inserted, updated or deleted. The payload names the table, the operation and
the primary key. It is not JSON.

## When to use it

Use it when a listener must know that a row changed, such as a cache
invalidator or a websocket bridge, and polling the table is too slow or too
heavy. The payload is small, so a listener that needs the full row reads it
back from the table.

## What the recipe does

1. Loads the extension into the recipe's own database.
2. Creates `tickets` and an after-row trigger that fires on insert, update and
   delete. The trigger calls `triggered_change_notification()`.
3. Runs `LISTEN tcn` in the same psql session, then inserts one ticket. psql
   prints each notification it receives, and the recipe captures that output.
   The regular expression pulls the payloads out of the printed text.
4. Checks that exactly one payload arrived and that it names the `tickets`
   table.

The check ends in an `assert`, so the recipe fails loudly if the notification
is missing, doubled, or names a different table.

## Things to know

- The payload looks like `"tickets",I,"id"='1'`. It has the quoted table name,
  the operation letter (`I` for insert, `U` for update, `D` for delete), and the
  primary key column and value. The recipe checks only the table name.
- The recipe reads psql's notification output, and the regular expression
  depends on psql's wording. The check runs through psql, not through a driver.
- The trailing `select 1` is not needed for the insert's notification to
  print. In a test run without it, the notification still appeared.
- Notifications are not stored. A session that is not listening at the time of
  the change never sees it.

## Run it

```bash
pytest tests/test_extension_recipes.py -k tcn
```

## Further reading

[PostgreSQL manual: tcn](https://www.postgresql.org/docs/18/tcn.html)
<!-- --8<-- [end:body] -->
