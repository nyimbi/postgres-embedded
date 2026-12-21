# pg_stash_advice

<!-- --8<-- [start:body] -->
Store planner advice per query id, and apply it when you choose.

## What it is

`pg_stash_advice` is a contrib module new in PostgreSQL 19. A *stash* is a
named table of advice strings keyed by query id. The advice is planner text,
such as `Index Scan using documents_pkey on documents`. A background worker can
apply the stashed advice to statements whose id matches, instead of you editing
queries or pinning plans by hand.

## When to use it

Use it when a plan regressed and you know the plan you want: you can record the
good plan for that query id and have it applied, without changing the SQL. It
is also a way to compare plans for the same statement over time.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates a stash named `recipe` with `pg_create_advice_stash`.
3. Records advice for query ids 42 and 43 with `pg_set_stashed_advice`.
4. Lists the stashes with `pg_get_advice_stashes`, which returns each name with
   its entry count, and asserts one stash with two entries.
5. Reads the entries back with `pg_get_advice_stash_contents`, which returns
   one row per query id.
6. Drops the stash with `pg_drop_advice_stash` and asserts the list is empty.

## Things to know

- The query id is the value PostgreSQL computes for a normalised statement;
  `pg_stat_statements` shows it as `queryid`. The recipe uses fixed ids because
  the stash does not verify that a statement with that id exists.
- Advice is text: the module stores it and the worker hands it to the planner.
  A malformed advice string is rejected when it is applied, not when it is
  stored.
- `pg_get_advice_stash_contents` takes the stash name as an `INOUT`
  parameter, so it is called with one argument and returns the name alongside
  each entry.
- The recipe does not start the advice worker; it only manages the stash.

## Run it

Standalone (it starts its own throwaway server), or through the harness:

```bash
python examples/recipes/extensions/pg_stash_advice/recipe.py
pytest tests/test_extension_recipes.py -k pg_stash_advice
```

## Further reading

[PostgreSQL contrib documentation](https://www.postgresql.org/docs/current/contrib.html)
<!-- --8<-- [end:body] -->
