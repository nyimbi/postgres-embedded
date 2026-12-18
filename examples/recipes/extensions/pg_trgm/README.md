# pg_trgm

<!-- --8<-- [start:body] -->
Fuzzy text search by trigram similarity.

## What it is

`pg_trgm` is a contrib module. It splits each string into three character
groups, called trigrams, and scores two strings by the trigrams they share. The
score, returned by `similarity()`, runs from 0 to 1. The module adds the `%`
operator, which matches strings whose similarity reaches a threshold, and the
operator class `gin_trgm_ops`, which lets a GIN or GiST index hold trigrams. The
same index also serves unanchored `LIKE` and `ILIKE` patterns.

## When to use it

Use it for "did you mean" lookups, typo tolerant search boxes, and fast
`ILIKE '%term%'` queries. A B-tree index cannot serve a pattern that starts with
a wildcard, but a trigram index can.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `products` with four names, and a GIN index on `name` built with
   `gin_trgm_ops`.
3. Searches for the misspelling `postgrs` with `%`, scores each match with
   `similarity()`, and sorts the best first. The assertion expects `PostgreSQL`
   to come first.
4. Searches with `ILIKE '%gres%'` and asserts the two names that contain it, in
   order.

## Things to know

- The `%` operator uses the `pg_trgm.similarity_threshold` setting, which is 0.3
  by default. A name scoring below that does not match.
- In a check run, `PostgreSQL` scored 0.46 and `Postgres embedded` scored 0.30
  against `postgrs`.
- The recipe checks the returned rows, not the query plan. Whether the index is
  used depends on the table size and the planner's estimates.
- The `ORDER BY name` in step 4 depends on the collation. The test database uses
  the C collation, which sorts by code point, so `PostgreSQL` comes before
  `Postgres embedded`. A locale collation can order them the other way.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_trgm
```

## Further reading

[PostgreSQL manual: pg_trgm](https://www.postgresql.org/docs/18/pgtrgm.html)
<!-- --8<-- [end:body] -->
