# amcheck

<!-- --8<-- [start:body] -->
Verifies that B-tree indexes are structurally sound.

## What it is

`amcheck` is a contrib module that checks the internal structure of B-tree
indexes. Its main function, `bt_index_check`, reads the index pages and raises
an error on the first inconsistency it finds. It reports damage. It does not
repair it.

## When to use it

Use it after a crash, after a storage fault, or when an index returns wrong
rows. It also suits a scheduled job that runs on the indexes that matter, so
damage is found before queries depend on it.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `readings`, a table of 5000 rows, and a B-tree index on `id`.
3. Calls `bt_index_check` on that index with `heapallindexed` set to true. That
   option also reads the table and confirms that every visible row has an entry
   in the index. It is the slower, more thorough mode.
4. Asserts that the output is blank. The function returns void, which psql
   prints as an empty line. Corruption would raise an error instead, so the
   assert fails only on unexpected output.

## Things to know

- `bt_index_check` checks B-tree indexes only. Other index types need other
  tools.
- With `heapallindexed` set to false, the function skips the table scan. That
  is cheaper, but it misses rows that are absent from the index.
- A void result prints as a blank line. A corruption error reaches Python as a
  `PsqlError`, not as output text.

## Run it

```bash
pytest tests/test_extension_recipes.py -k amcheck
```

## Further reading

[PostgreSQL manual: amcheck](https://www.postgresql.org/docs/18/amcheck.html)
<!-- --8<-- [end:body] -->
