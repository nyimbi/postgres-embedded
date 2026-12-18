# lo

<!-- --8<-- [start:body] -->
Keep large objects in step with the rows that reference them.

## What it is

`lo` provides a domain called `lo`, which is an `oid` that names a large object,
and the trigger function `lo_manage`. A column of type `lo` holds the OID of a
large object. The trigger removes the large object that a row no longer
references, when the row is updated or deleted.

## When to use it

Use it when a table stores files as PostgreSQL large objects and you want the
server to remove the object when the row goes away or changes. Without the
trigger, each deleted row leaves its large object behind, and you have to find
and remove those objects yourself.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `documents` with a `body lo` column. It adds a trigger that runs
   `lo_manage(body)` before each update or delete on each row, and inserts one
   row whose body is a large object made from the bytes `first draft`. Passing `0`
   to `lo_from_bytea` asks the server to assign a new OID.
3. Counts the rows in `pg_largeobject_metadata`, which has one row per large
   object. The count is one after the insert.
4. Replaces the body with a new large object. The trigger removes the old one
   during the update, so the count is still one. Without the trigger it would be
   two.
5. Deletes the row. The trigger removes the large object it referenced, and the
   count goes to zero.

Each count is checked with an `assert`, so the recipe fails loudly if the
extension returns anything else.

## Things to know

- Without the trigger, a deleted row leaves its large object in
  `pg_largeobject_metadata`. A scratch table without the trigger kept its object
  after the row was deleted.
- `lo_manage` acts only on the column it is given. Large objects referenced from
  other columns need their own trigger.
- The trigger is a row-level trigger, so it runs once for each affected row.

## Run it

```bash
pytest tests/test_extension_recipes.py -k lo
```

## Further reading

[PostgreSQL manual: lo](https://www.postgresql.org/docs/18/lo.html)
<!-- --8<-- [end:body] -->
