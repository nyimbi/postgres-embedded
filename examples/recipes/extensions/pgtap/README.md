# pgtap

<!-- --8<-- [start:body] -->
Unit tests for SQL, written in SQL and reported as TAP.

## What it is

pgTAP is a set of test functions that run inside PostgreSQL. `plan(n)` declares how
many tests to expect. `ok`, `is` and `isnt` each run one test and print a line for
it. `finish()` closes the run. The output is TAP (Test Anything Protocol), a plain
text format that most test harnesses can read.

## When to use it

Use it to test functions, triggers and constraints in the database itself. The same
checks then run in CI and against a migration in staging, with no application code
in between.

## What the recipe does

1. Creates the extension in the throwaway database. This makes the test functions
   available in that database.
2. Runs a script of five `select` statements as one `psql` call. The script declares
   three tests, runs an `ok`, an `is` and an `isnt`, and finishes. `tuples_only=True`
   removes column headers, so the returned text is only TAP lines.
3. Asserts that the output contains the plan line `1..3`, a line for the first test
   that passed, and no `not ok` line.

## Things to know

- A failing test prints `not ok` and the script keeps going. The recipe therefore
  checks the text of the output as well as whether `psql` succeeded.
- `tuples_only=True` is needed to get plain TAP output. Without it, psql adds table
  formatting around each result.
- pgTAP is a third-party project, not part of contrib.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pgtap
```

## Further reading

[pgTAP project](https://pgtap.org/)
<!-- --8<-- [end:body] -->
