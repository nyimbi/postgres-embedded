# autoinc

<!-- --8<-- [start:body] -->
Fills an integer column from a sequence on insert.

## What it is

`autoinc` is a contrib trigger function, documented on the `spi` module page.
Attached to a table as a `BEFORE INSERT` trigger, it reads the next value from
a named sequence and writes it into a named integer column. The column stays a
plain `int` with no default and no `serial` type.

## When to use it

Use it on tables that need a sequence-backed key but must keep the column a
plain integer, for example when an older schema or import tool expects that
layout. For new tables, a `serial` or identity column is the simpler choice.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates the sequence `invoice_seq`, the table `invoices` with an `int`
   primary key, and a `BEFORE INSERT` trigger that calls
   `autoinc('id', 'invoice_seq')`. Then it inserts two rows that name only
   `note`.
3. Reads the rows back in id order and asserts that the ids are 1 and 2, with
   the notes `first` and `second`.

## Things to know

- The trigger takes two arguments: the column to fill and the sequence to draw
  from.
- It runs before the insert, so the primary key is checked with the id already
  filled in.
- An insert that names the id keeps the value it gives. In a check run on this
  setup, an insert with id 7 stored 7.

## Run it

```bash
pytest tests/test_extension_recipes.py -k autoinc
```

## Further reading

[PostgreSQL manual: spi](https://www.postgresql.org/docs/18/contrib-spi.html)
<!-- --8<-- [end:body] -->
