# pg_stat_kcache

<!-- --8<-- [start:body] -->
Operating system resource use per statement.

## What it is

`pg_stat_kcache` is a third-party extension from the powa-team project. It sits
on top of `pg_stat_statements`. For each statement it adds the CPU time and the
physical reads and writes that the operating system recorded, through the
function `pg_stat_kcache()`. That function returns one row per statement, which
joins to `pg_stat_statements` on `queryid`, `dbid` and `userid`.

## When to use it

Use it to tell CPU-bound statements from I/O-bound ones. High user time points at
the plan or at the amount of data scanned. High reads point at cache misses.

## What the recipe does

1. Creates `pg_stat_statements`, then `pg_stat_kcache`.
2. Creates `kc_probe`, a table of 20000 rows with a 100 character body.
3. Runs one count that reads every row of `kc_probe`.
4. Joins `pg_stat_kcache()` to `pg_stat_statements` and keeps the statement whose
   text starts with `select count(*) from kc_probe`, in this database.
5. Asserts that the statement has at least one call and that its user and system
   CPU times are not negative.

## Things to know

- Both extensions must be preloaded, and `pg_stat_statements` must come first.
  The recipe's `PRELOAD` list keeps that order.
- The CPU times are in seconds.
- The assertions check that the figures are present and sane. They do not require
  physical reads. In a check run `exec_reads` was 0 and `exec_user_time` was about
  0.003 seconds, so the probe did not show any cache miss.
- The join uses `queryid`, `dbid` and `userid`, which are among the columns that
  `pg_stat_statements` keys its rows on.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_stat_kcache
```

## Further reading

[pg_stat_kcache project](https://github.com/powa-team/pg_stat_kcache)
<!-- --8<-- [end:body] -->
