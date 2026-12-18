# intarray

<!-- --8<-- [start:body] -->
Operators and GiST/GIN indexes for int4 arrays.

## What it is

`intarray` treats an `int[]` column as a set of integer ids. It adds the
`query_int` type and the `@@` operator, which match an array against a boolean
expression such as `1 & 2 | 6`. It also adds functions to sort, deduplicate and
locate elements, and the `gin__int_ops` and `gist__int_ops` index operator
classes.

## When to use it

Use it when a row carries a short list of integer ids, such as tag ids or
category ids, and you want set questions answered without a join table. If you
only need plain containment on an `int[]` column, the built-in array operators
may be enough. `intarray` adds the boolean `query_int` syntax, the set functions
and its own index operator classes.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `posts`, a table of four rows with an `int[]` column called `tags`,
   and a GIN index on `tags` that uses the `gin__int_ops` operator class.
3. Runs a `query_int` match with `@@`. The expression `(1 & 2) | 6 & !3` means
   tag 1 and tag 2, or tag 6, but not tag 3. The assertion expects rows 1 and 4.
   Row 1 has tags 1 and 2 and no 3. Row 4 has tag 6 and no 3. Rows 2 and 3 do not
   match, so the assertion also checks that the expression rejects them.
4. Sorts and deduplicates the tags of row 3 with `sort_asc(uniq(sort(tags)))`.
   Row 3 is already sorted and has no repeats, so this step checks the shape of
   the result, not a change to the data.
5. Looks up the position of tag 3 in row 2 with `idx(tags, 3)`. Positions start
   at 1, so the answer is 2.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- In `query_int` syntax, `&` means AND, `|` means OR and `!` means NOT. `&`
  binds more tightly than `|`: `'{2}'` matches `'2 | 1 & 3'`, which holds only if
  `1 & 3` is evaluated first. Add parentheses when the meaning matters.
- Arrays with a NULL element are rejected. `sort(array[1, null])` raises
  `array must not contain nulls`.
- `idx` returns a 1-based position.
- On a table with four rows the planner may skip the GIN index and read the table
  directly. The index matters on large tables.

## Run it

```bash
pytest tests/test_extension_recipes.py -k intarray
```

## Further reading

[PostgreSQL manual: intarray](https://www.postgresql.org/docs/18/intarray.html)
<!-- --8<-- [end:body] -->
