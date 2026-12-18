# pg_cron

<!-- --8<-- [start:body] -->
Run SQL on a timetable, inside the server.

## What it is

`pg_cron` runs SQL commands on a schedule from inside PostgreSQL. Jobs are rows
in the `cron.job` table. A background worker reads that table and runs each job
when its cron expression matches. An expression such as `0 3 * * *` means 03:00
every day.

## When to use it

Use it for housekeeping that has to run on a schedule without an external cron
host: a nightly vacuum, partition maintenance or a materialized view refresh.

## What the recipe does

1. Loads the extension. The module sets `PRELOAD = ['pg_cron']`, so the harness
   starts the server with `pg_cron` in `shared_preload_libraries`. The extension is
   created with no database argument, so it goes into the scheduler database,
   which is `postgres` by default.
2. Schedules one job with `cron.schedule_in_database`. The arguments are the job
   name, the schedule `0 3 1 1 *`, the command `select 1`, and the recipe's
   database. The schedule's fields are minute, hour, day of month, month and day
   of week. `0 3 1 1 *` means 03:00 on 1 January. The command does nothing, and
   the job is set to run in the recipe's own database. The function returns the
   job id.
3. Reads the job back from `cron.job` and checks that the id, database and
   schedule match what was passed in.
4. Removes the job with `cron.unschedule`, in a `finally` block. The removal runs
   even when the check fails, so the server keeps no schedule from the recipe.

The check ends in an `assert`, so the recipe fails loudly if pg_cron returns
anything else.

## Things to know

- The library must be in `shared_preload_libraries` when the server starts. A
  running server cannot load it, so the recipe needs the `PRELOAD` attribute.
- The scheduler lives in one database, named by `cron.database_name`. Enable the
  extension there. For jobs that run in other databases, use
  `cron.schedule_in_database`, as the recipe does.
- The job is scheduled for 1 January only, and its command is `select 1`, so a
  run during the test would change nothing.

## Run it

```bash
pytest tests/test_extension_recipes.py -k pg_cron
```

## Further reading

[pg_cron project](https://github.com/citusdata/pg_cron)
<!-- --8<-- [end:body] -->
