# citext

<!-- --8<-- [start:body] -->
Case-insensitive text type.

## What it is

`citext` is a contrib module that adds a `citext` column type. It stores text as
typed and keeps the original case. Comparisons, primary keys and unique
constraints ignore case.

## When to use it

Use it for email addresses and usernames that must be unique regardless of case.
Equality and uniqueness then ignore case, so queries need no `lower()` call.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `users` with a `citext` primary key on `email`, and inserts
   `Ada@Example.com`.
3. Looks up `ada@example.COM` and asserts that the row comes back in its stored
   case, `Ada@Example.com`.
4. Inserts `ADA@example.com` with `on conflict do nothing`. The primary key
   rejects it, the clause skips it, and the recipe asserts that the table still
   holds one row.

## Things to know

- Without `on conflict do nothing`, the insert fails with a duplicate key error
  on `users_pkey`. The clause turns that error into a silent skip. It also
  skips any other unique violation on the same insert, and the email one is
  just one of those.
- The stored value keeps the case it was first written with.

## Run it

```bash
pytest tests/test_extension_recipes.py -k citext
```

## Further reading

[PostgreSQL manual: citext](https://www.postgresql.org/docs/18/citext.html)
<!-- --8<-- [end:body] -->
