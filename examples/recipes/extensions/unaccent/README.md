# unaccent

<!-- --8<-- [start:body] -->
Remove diacritics so that a search for `hotel` matches `Hôtel`.

## What it is

`unaccent` provides two things. The `unaccent()` function removes accents from
text, so `Hôtel` becomes `Hotel`. The `unaccent` text search dictionary does
the same for the tokens that full-text search works on. The function leaves
case alone.

## When to use it

Use it for search that ignores accents, such as matching place names typed
without accents. The recipe does not change the stored text. It builds a text
search configuration that normalises both the stored text and the search
term, so the data keeps its accents.

## What the recipe does

1. Loads the extension into the recipe's own database.
2. Calls `unaccent()` on a literal, `'Hôtel Café Zoë'`, and checks the result is
   `Hotel Cafe Zoe`. The capitals stay.
3. Creates a text search configuration `accent_simple` as a copy of `simple`.
   It maps word tokens through `unaccent` first and then `simple`. It also
   creates `places` and inserts three names with and without accents.
4. Runs a full-text match for `hotel` against `to_tsvector` of each name, both
   using `accent_simple`.
5. Checks that only `Hôtel du Lac` matches.

Each check ends in an `assert`, so the recipe fails loudly if the match changes.

## Things to know

- The text search configuration belongs to the database it is created in. The
  recipe creates it in its own throwaway database.
- Both sides of `@@` must use the same configuration. In a test run, the same
  `hotel` query with the plain `simple` configuration matched nothing.
- The order in the mapping matters. `unaccent` runs first, then `simple`
  lowercases the result.
- The stored text keeps its accents. Only the search tokens are normalised.

## Run it

```bash
pytest tests/test_extension_recipes.py -k unaccent
```

## Further reading

[PostgreSQL manual: unaccent](https://www.postgresql.org/docs/18/unaccent.html)
<!-- --8<-- [end:body] -->
