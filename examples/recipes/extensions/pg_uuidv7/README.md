# pg_uuidv7

<!-- --8<-- [start:body] -->
Time-ordered UUID version 7 generation.

## What it is

`pg_uuidv7` is a third-party extension from the fboulnois project. It provides
`uuid_generate_v7()`, which returns a UUID version 7. The leading 48 bits of
such a UUID are a Unix timestamp in milliseconds, and the rest is random. It also
provides `uuid_v7_to_timestamptz(uuid)`, which reads the timestamp back out of a
key.

## When to use it

Use it for primary keys that stay roughly in creation order. New keys then land
at the right edge of a B-tree instead of scattering across it. The creation time
can also be read from the key, which can save a timestamp column.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `orders` with a UUID primary key whose default is `uuid_generate_v7()`,
   and inserts 50 rows.
3. Asserts that the timestamp never goes backwards along the key order. A
   `lag()` window function compares each row with the one before it.
4. Asserts that character 14 of each key's text form is `7`, the version digit.
5. Asserts that every embedded timestamp is within a minute of `now()`.

## Things to know

- Keys sort by time to the millisecond, not to the microsecond. Two keys created
  in the same millisecond are ordered by their random bits. The recipe therefore
  checks for timestamps that go backwards, not for strict insert order.
- The version digit is the first character of the third group of the text form.
  That position is character 14 counted from zero.
- The keys are generated when the row is inserted, through the column default.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_uuidv7
```

## Further reading

[pg_uuidv7 project](https://github.com/fboulnois/pg_uuidv7)
<!-- --8<-- [end:body] -->
