# refint

<!-- --8<-- [start:body] -->
Referential integrity as trigger functions.

## What it is

`refint` provides two trigger functions, `check_primary_key` and
`check_foreign_key`, that enforce a link between a child table and a parent table.
They do the same job as a foreign key constraint, but you attach them to each table
as triggers. The PostgreSQL manual says the built-in foreign key mechanism
superseded them, and that the module will be removed in PostgreSQL 20.

## When to use it

Use it only where a schema already depends on these triggers, such as a migration
from an older trigger-based design. New schemas should use foreign key constraints,
which are faster to write and visible to the planner.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `parent` and `child` tables and attaches two triggers. `child_refint`
   runs `check_primary_key` on the child table, and `parent_refint` runs
   `check_foreign_key` on the parent table with the `restrict` action. It inserts
   two parents and one child.
3. Inserts a child whose `parent_id` is 99. The child-side trigger finds no such
   parent and raises an error. The recipe asserts that the error message is
   `tuple references non-existent key`.
4. Deletes parent 1 while child 1 refers to it. The parent-side trigger uses
   `restrict`, so it raises an error and the delete does not happen. The recipe
   asserts that the message is `tuple is referenced in`.
5. Deletes parent 2, which has no children, and asserts that only parent 1 remains.

## Things to know

- Each trigger takes its arguments as strings. `check_primary_key` takes the
  foreign key column, the referenced table and the referenced column. The manual
  says to create it as an `AFTER INSERT OR UPDATE` trigger.
- `check_foreign_key` takes the number of referencing tables, the action, the key
  columns of the parent, then the referencing table and its columns. The actions
  are `cascade`, `restrict` and `setnull`.
- The referenced key columns should be `NOT NULL` and have a unique index. The
  `id int primary key` column on `parent` meets that condition.
- Table and column names are copied into the generated SQL as they are. Double quote
  any name that needs it when you write the `create trigger` statement.
- The recipe reads the error text from `stderr`, because the trigger raises an
  error and `psql` exits with a failure code.

## Run it

```bash
pytest tests/test_extension_recipes.py -k refint
```

## Further reading

[PostgreSQL manual: refint](https://www.postgresql.org/docs/18/contrib-spi.html)
<!-- --8<-- [end:body] -->
