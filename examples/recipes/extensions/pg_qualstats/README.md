# pg_qualstats

<!-- --8<-- [start:body] -->
Collect the WHERE-clause predicates that queries actually use.

## What it is

`pg_qualstats` is a third-party extension from the powa-team project. It samples
queries as they run and records each predicate in a WHERE clause: the relation,
the column, the operator, and how often that predicate was used. The view
`pg_qualstats` returns one row per recorded predicate.

## When to use it

Use it to decide which columns deserve an index. Point it at a staging copy of
real traffic, then build the indexes that the counts justify. A column that is
filtered on often and never indexed is a candidate.

## What the recipe does

1. Creates the extension in the throwaway database.
2. Creates `orders_qs`, a table of 1000 rows where `customer_id` cycles through
   0 to 99.
3. Sets `pg_qualstats.sample_rate` to 1, so every query is recorded, then runs
   three counts that filter on `customer_id` with different values. The set and
   the counts run in one psql session, so the setting applies to all three.
4. Reads the `occurences` counts for predicates on `orders_qs` in this database.
5. Asserts that the counts add up to at least 3.

## Things to know

- The extension must be listed in `shared_preload_libraries`. The recipe declares
  that with `PRELOAD`.
- The default `sample_rate` records only a small fraction of queries. It was 0.01
  in a check run, so without step 3 most queries would not be counted.
- The column is spelled `occurences` in the extension. The recipe uses that
  spelling.
- In a check run, each of the three queries produced its own row, with one
  occurrence each. The recipe sums the rows and does not rely on that grouping.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_qualstats
```

## Further reading

[pg_qualstats project](https://github.com/powa-team/pg_qualstats)
<!-- --8<-- [end:body] -->
