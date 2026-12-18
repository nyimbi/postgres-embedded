# hstore

<!-- --8<-- [start:body] -->
Key/value pairs stored in a single column.

## What it is

`hstore` adds a column type that holds a set of text keys, each with a text
value, in one column. It has operators for reading a value by key, testing
whether a key exists, and testing whether one set of pairs contains another.
The values are all text.

## When to use it

Use it for sparse attributes that differ from row to row, such as product
options, import metadata, or tags with values. It avoids one column per
attribute or one table per attribute set. If the data is nested, or you need
numbers and arrays as values, use `jsonb` instead, since `hstore` is flat and
text-only.

## What the recipe does

1. Creates the extension, which provides the `hstore` type.
2. Creates a `products` table with an `hstore` column, inserts three products
   with different keys, and adds a GIN index on the column.
3. Reads the `size` value of `tee-1` with `->`. The result is `M`.
4. Lists the products that have a `colour` key with `?`. That is `tee-1` and
   `tee-2`, but not the mug.
5. Lists the products that contain the pair `"colour"=>"red"` with `@>`. That
   is `tee-1` only.

Each query sits in an `assert`, so the recipe fails if a result differs.

## Things to know

- `->` returns NULL for a key that is not present. It does not raise an error.
- `?` checks the key only. `@>` checks the key and the value together.
- A key appears at most once in one value, so each product has one size, one
  colour, and so on.
- The GIN index is what makes `?` and `@>` fast on large tables. The recipe has
  three rows, so it only shows that the queries return the right rows.
- Quoting keys and values in the input is safe even when it is not needed.
  Values with spaces, commas, or `=>` must be quoted.

## Run it

```bash
pytest tests/test_extension_recipes.py -k hstore
```

## Further reading

[PostgreSQL manual: hstore](https://www.postgresql.org/docs/18/hstore.html)
<!-- --8<-- [end:body] -->
