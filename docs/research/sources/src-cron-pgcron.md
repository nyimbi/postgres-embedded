# src-cron-pgcron
- title: pg_cron README
- publisher: Citus Data
- url: https://github.com/citusdata/pgcron
- fetched: 2026-12-18
- sha256: fb58c63d9b5c01ec184a7d5107e12ad5603b6ea481562d567cb90dccd2fd16c1
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'pg_cron' selected from the stored markdown (passage 1)"
- locator: "keyword 'pg_cron' selected from the stored markdown (passage 2)"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "line containing 'job_run_details' selected from the stored markdown"
- locator: "line about concurrency selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

> pg_cron can run multiple jobs in parallel, but only one instance of each specific job at a time. If a second instance is triggered before the first finishes, it’s queued and starts as soon as the first one completes.

## Passage 2
- locator: "selected from the stored markdown"

> By default, the pg_cron background worker expects its metadata tables to be created in the "postgres" database. However, you can configure this by setting the `cron.database_name`

## Passage 3
- locator: "selected from the stored markdown"

> The records in the table are not cleaned automatically, but every user that can schedule cron jobs also has permission to delete their own `cron.job_run_details`

## Passage 4
- locator: "selected from the stored markdown"

> SELECT cron.schedule('delete-job-run-details', '0 12 * * *', $$DELETE FROM cron.job_run_details WHERE end_time < now() - interval '7 days'$$);

## Passage 5
- locator: "selected from the stored markdown"

> -- Delete old cron.job_run_details records of the current user every day at noon

## Passage 6
- locator: "selected from the stored markdown"

> Alternatively, pg_cron can be configured to use background workers. In that case, the number of concurrent jobs is limited by the `max_worker_processes`

## Passage 7
- locator: "selected from the stored markdown"

> in postgresql.conf. Note that pg_cron does not run any jobs as a long a server is in hot standby mode, but it automatically starts when the server is promoted.

## Passage 8
- locator: "selected from the stored markdown"

> Especially when you have jobs that run every few seconds, it can be a good idea to clean up regularly, which can easily be done using pg_cron itself:

## Passage 9
- locator: "selected from the stored markdown"

> After restarting PostgreSQL, you can create the pg_cron functions and metadata tables using `CREATE EXTENSION pg_cron`

## Passage 10
- locator: "evidence-supporting line selected from the stored markdown"

> To start the pg_cron background worker, you need to add pg_cron to `shared_preload_libraries`

## Passage 11
- locator: "evidence-supporting line selected from the stored markdown"

> # required to load pg_cron background worker on start-up

## Claim

pg_cron runs SQL on a schedule inside the database, with a job table and a history view.

## Stop

Nothing about overlapping-run protection beyond PostgreSQL's own.
