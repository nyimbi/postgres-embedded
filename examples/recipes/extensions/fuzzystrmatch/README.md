# fuzzystrmatch

<!-- --8<-- [start:body] -->
Edit distance and phonetic codes for strings.

## What it is

`fuzzystrmatch` adds functions that compare strings by how they are spelled or
how they sound. `levenshtein()` counts the single-character edits between two
strings. `soundex()` and the other phonetic functions, such as `metaphone()`,
map a string to a short code, so names that sound alike get the same code.

## When to use it

Use it to find duplicate customer records where spellings differ, or to offer
"did you mean" suggestions ranked by edit distance. Phonetic codes help with
names that are heard more often than read. Both kinds of function are
approximate: they find candidates for a person to confirm, not exact matches.

## What the recipe does

1. Creates the extension.
2. Creates a `customers` table with `Robert Smith`, `Rupert Smyth` and
   `Alice Jones`.
3. Finds the rows whose `soundex()` code matches `Robert Smith`, excluding the
   name itself. Both `Robert Smith` and `Rupert Smyth` code to `R163`, so the
   expected result is `Rupert Smyth`. The assertion also accepts an empty list,
   so it is looser than the check the query makes.
4. Checks that `levenshtein('kitten', 'sitting')` is 3: replace k with s,
   replace e with i, and add g.
5. Ranks all customers by distance to `Robert Smith` and keeps the closest.
   The assertion checks that the best match is the name itself at distance 0.

## Things to know

- `levenshtein()` is case sensitive. `robert` and `Robert` are one edit apart.
- `soundex()` is designed for English names. Its output for other languages
  may not match how a person would hear the name.
- Distance functions cannot use an ordinary index, so the ranking query reads
  every row. On a large table, filter the candidates first, for example on a
  `soundex` value, and compute distances only for those rows.
- The extension has no preload requirement and no configuration.

## Run it

```bash
pytest tests/test_extension_recipes.py -k fuzzystrmatch
```

## Further reading

[PostgreSQL manual: fuzzystrmatch](https://www.postgresql.org/docs/18/fuzzystrmatch.html)
<!-- --8<-- [end:body] -->
