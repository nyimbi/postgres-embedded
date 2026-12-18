# ltree

<!-- --8<-- [start:body] -->
Hierarchical label paths.

## What it is

`ltree` stores a path of labels separated by dots, such as
`Top.Science.Astronomy`, as one value. It has operators for ancestors and
descendants, a function that gives the depth of a path, a function that slices
labels out of a path, and GiST and btree index support.

## When to use it

Use it for category trees, organisation charts and folder paths, when you query
whole subtrees. A parent column with recursive queries can do the same job, but
`ltree` keeps the full path in one indexed value.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `categories`, keyed by `path`, with five rows that form a small tree
   under `Top`. It adds a GiST index on `path`.
3. Lists the subtree under `Top.Science` with `<@`, which reads "is a descendant
   of, or equal to". The result is Science, Astronomy and Cosmology, in path
   order. Hobbies is not in the subtree.
4. Lists the ancestors of `Top.Science.Astronomy.Cosmology` with `@>`, which
   reads "is an ancestor of, or equal to". `nlevel(path)` gives the number of
   labels, so the depths are 1, 2, 3 and 4 for Top, Science, Astronomy and
   Cosmology.
5. Slices a path with `subpath('Top.Science.Astronomy', 1, 2)`. The offset is
   zero-based, so offset 1 starts at `Science`, and the length of 2 keeps two
   labels, giving `Science.Astronomy`.

Each check ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- `<@` and `@>` are mirror images. The arrow points at the ancestor: `a <@ b`
  means `a` sits under `b`.
- Both operators match a path against itself. `Top.Science` is in its own
  subtree.
- A label cannot contain a dot, because the dot separates labels.
- With five rows the planner may skip the GiST index. The index matters on large
  trees.

## Run it

```bash
pytest tests/test_extension_recipes.py -k ltree
```

## Further reading

[PostgreSQL manual: ltree](https://www.postgresql.org/docs/18/ltree.html)
<!-- --8<-- [end:body] -->
