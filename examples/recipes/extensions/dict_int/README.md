# dict_int

<!-- --8<-- [start:body] -->
Text search dictionary for integers.

## What it is

`dict_int` adds a text search dictionary template and a ready-made dictionary
named `intdict`. When a token is an integer, the dictionary keeps only the
leading digits you allow and can drop the sign. Full text search then indexes
the shortened form, so long digit strings produce short lexemes.

## When to use it

Use it for long digit strings, such as account or serial numbers, where only
the leading digits matter for matching. It also helps when `-42` and `42`
should match each other. For ordinary words, the built-in `simple` dictionary
is the right choice.

## What the recipe does

1. Creates the extension, which adds the `intdict` dictionary with its default
   settings.
2. Runs `ts_lexize('intdict', '12345678')`. The default `maxlen` is 6, so the
   result is `123456`. It then runs `ts_lexize` on `-42` and gets `-42` back,
   because the default keeps the sign.
3. Changes the dictionary to `maxlen = 4` and `absval = true`.
4. Repeats both checks. The 8-digit number now gives `1234`, and `-42` gives
   `42`.

Each `ts_lexize` call sits in an `assert`, so the recipe fails if the
dictionary returns a different value.

## Things to know

- `ts_lexize` runs one dictionary on one token and returns the lexemes as an
  array. It is the quickest way to test a dictionary's settings.
- `maxlen` keeps leading digits, not trailing ones. `12345678` becomes
  `123456`, not `345678`.
- `absval` is off by default, so the sign stays in the token.
- Changing the settings does not rewrite tokens that are already stored. Rebuild
  any stored `tsvector` columns and their indexes after a change.

## Run it

```bash
pytest tests/test_extension_recipes.py -k dict_int
```

## Further reading

[PostgreSQL manual: dict_int](https://www.postgresql.org/docs/18/dict-int.html)
<!-- --8<-- [end:body] -->
