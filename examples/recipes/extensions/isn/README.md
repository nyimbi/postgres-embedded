# isn

<!-- --8<-- [start:body] -->
Validated product numbers (ISBN, ISMN, ISSN, EAN13, UPC).

## What it is

`isn` adds column types for international standard numbers: `isbn`, `isbn13`,
`ismn`, `issn`, `ean13` and `upc`. Each type checks the check digit when a value
is read in, and rejects a number whose check digit is wrong. Casting an `isbn`
value to `isbn13` converts the ten-digit form to the thirteen-digit form.

## When to use it

Use it for book, journal and retail code columns where bad check digits must be
rejected by the database. A plain `text` column with an application-side check
also works. The type moves that check into the schema, so every writer gets it.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `books`, where the primary key is an `isbn13` column. It inserts one
   book with the ISBN-13 `978-0-14-044926-6`. The type accepts the hyphens.
3. Looks up the book by its ISBN-10, `0140449264`. The query casts the value to
   `isbn` and then to `isbn13`, which converts it to the thirteen-digit form. The
   row is found, so the converted value equals the stored one.
4. Checks that `0140449265` is not a valid ISBN, because its last digit is wrong.
   `pg_input_is_valid(text, type)` returns `false` instead of raising an error,
   so the recipe can test the rejection without catching an exception.

Each query ends in an `assert`, so the recipe fails loudly if the extension
returns anything else.

## Things to know

- A bad check digit is rejected when the value is read in, so such a value
  cannot reach a column of this type.
- `pg_input_is_valid` needs PostgreSQL 16 or later.
- The ISBN-10 lookup works because the conversion produces the same value that
  the primary key stores.

## Run it

```bash
pytest tests/test_extension_recipes.py -k isn
```

## Further reading

[PostgreSQL manual: isn](https://www.postgresql.org/docs/18/isn.html)
<!-- --8<-- [end:body] -->
