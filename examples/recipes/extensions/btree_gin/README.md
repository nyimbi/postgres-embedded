# btree_gin

<!-- --8<-- [start:body] -->
B-tree operator classes for GIN indexes.

## What it is

`btree_gin` is a contrib module. It supplies B-tree operator classes for scalar
types such as `text` and `int`, so those columns can sit in a GIN index. GIN
handles arrays and `jsonb` well, but it cannot index plain scalars on its own.

## When to use it

Use it when one GIN index has to cover a scalar column next to an array or
`jsonb` column, such as a category and a tag list filtered together.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `articles` with a `text` category and a `text[]` of tags, inserts
   four rows, and builds one GIN index on `(category, tags)`.
3. Filters for the category `games` and the tag `sale`. The `@>` operator is
   the array "contains" test: the left array holds every element of the right.
4. Asserts that the matching ids are 3 and 4.

## Things to know

- The recipe checks the rows the query returns. It does not check that the
  planner uses the index.
- The `tags` column uses GIN's built-in array support. `btree_gin` is needed
  only for the scalar `category` column.

## Run it

```bash
pytest tests/test_extension_recipes.py -k btree_gin
```

## Further reading

[PostgreSQL manual: btree_gin](https://www.postgresql.org/docs/18/btree-gin.html)
<!-- --8<-- [end:body] -->
