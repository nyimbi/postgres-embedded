# pg_prewarm

<!-- --8<-- [start:body] -->
Load a relation's pages into the buffer cache.

## What it is

`pg_prewarm` is a contrib module. It provides `pg_prewarm(relation, mode, fork,
first_block, last_block)`, which reads the pages of a table or index and
returns how many blocks it read. The mode `buffer`, the default, reads the
pages into shared buffers. The other modes are `prefetch`, which asks the
operating system to read ahead, and `read`, which reads blocks without keeping
them in shared buffers.

## When to use it

Use it after a restart to warm a hot table and its indexes before traffic
arrives. Without warming, the first requests read those pages from disk.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `hot`, a table of 10000 rows with a 200 byte body, and a B-tree index
   on `id`. The rows are large enough to fill about 300 pages.
3. Warms the table with the default mode and records the block count.
4. Warms the index with `'buffer'` given explicitly, and records that count.
   `'buffer'` is also the default, so the argument only makes the intent visible.
5. Asserts that each call read at least one block, then returns both counts.

## Things to know

- The assertions check the block counts only. They do not measure whether later
  queries are faster.
- In a check run the table reported 295 blocks, which matches the table's size in pages,
  and the index reported 30.
- The recipe does not check the cache after warming. It checks what the function
  returned.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_prewarm
```

## Further reading

[PostgreSQL manual: pg_prewarm](https://www.postgresql.org/docs/18/pgprewarm.html)
<!-- --8<-- [end:body] -->
