# semver

<!-- --8<-- [start:body] -->
Semantic version numbers with correct ordering.

## What it is

`semver` adds one data type, `semver`, that holds a version number in the
Semantic Versioning format, such as `1.9.0`, `1.10.0` or `2.0.0-rc.1`. Values
compare by version precedence: `1.10.0` is newer than `1.9.0`, and a
pre-release such as `1.9.0-rc.1` sorts before the release it leads up to.
The comparison operators use this ordering, so `ORDER BY`, `<` and `>=` all
follow it.

## When to use it

Use it for package, release and migration versions where order matters. Text
sorting puts `1.10.0` before `1.9.0`, which is wrong for versions. If you only
store and display versions and never compare them, a plain `text` column is
enough.

## What the recipe does

1. Loads the extension into the recipe's own database.
2. Creates `releases` with a `semver` column and inserts four versions out of
   order: `1.10.0`, `1.9.0`, `1.9.0-rc.1` and `2.0.0`.
3. Sorts the table by the `semver` column and checks the order is `1.9.0-rc.1`,
   `1.9.0`, `1.10.0`, `2.0.0`. The `::text` cast only changes how each value is
   returned.
4. Checks that `1.2.3` is less than `1.10.0`. Both literals carry an explicit
   `::semver` cast.
5. Keeps the versions at or above `1.9.0` and takes the smallest. The answer is
   `1.9.0`, because the pre-release `1.9.0-rc.1` sorts below it.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- Text order is wrong for versions. `order by version::text` puts `1.10.0`
  before `1.9.0`.
- A pre-release sorts before its release: `1.9.0-rc.1` is less than `1.9.0`.
- The `::semver` casts on the literals make the comparison use the semver
  operators.

## Run it

```bash
pytest tests/test_extension_recipes.py -k semver
```

## Further reading

[pg-semver on GitHub](https://github.com/theory/pg-semver)
<!-- --8<-- [end:body] -->
