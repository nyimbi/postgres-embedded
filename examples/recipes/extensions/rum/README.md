# rum

<!-- --8<-- [start:body] -->
Full-text search index that returns ranked results from the index.

## What it is

`rum` is an index method for `tsvector` columns, the type PostgreSQL uses for full-text
search. Like GIN, it answers `@@` match queries. Unlike GIN, it can also store word
positions, so it can order matches by the distance between the query words through
the `<=>` operator.

## When to use it

Use it when full-text matches must be ordered by how close the query words sit to
each other, and you want the index to return them in that order instead of sorting
afterwards. It suits short documents where word proximity matters. `rum` is a
third-party extension, not part of contrib.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `docs` with a `tsvector` column, inserts three short documents, and builds
   a rum index with the `rum_tsvector_ops` operator class.
3. Finds documents that contain both `ranking` and `distance`, and computes the
   distance `<=>` for each. Only document 2 contains both words, so the recipe
   asserts that it is the only hit.
4. Finds documents that contain `tea` and asserts that document 3 is returned.

## Things to know

- `to_tsvector('english', ...)` lower-cases the text, drops common words such as
  "with" and "from", and stems the rest. "ranking" is stored as `rank`, so the query
  is written with `ranking` but matches `rank` in the index.
- A smaller `<=>` distance means the query words are closer together in the
  document.
- On this three-row table the default plan is a sequential scan followed by a sort,
  and the index is not used. With `enable_seqscan` turned off, the plan becomes an
  index scan that returns rows already in `<=>` order, with no sort step. The index
  pays off on larger tables.
- The recipe does not depend on the plan. Its assertions check the results only.

## Run it

```bash
pytest tests/test_extension_recipes.py -k rum
```

## Further reading

[rum project](https://github.com/postgrespro/rum)
<!-- --8<-- [end:body] -->
