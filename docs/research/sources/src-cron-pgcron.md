# src-cron-pgcron
- title: pg_cron README
- publisher: Citus Data
- url: https://github.com/citusdata/pgcron
- fetched: 2026-12-18
- sha256: fb58c63d9b5c01ec184a7d5107e12ad5603b6ea481562d567cb90dccd2fd16c1
- conversion: trafilatura 2.0 (markdown)
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"

## Passage 1
- locator: "passage starting 'pg_cron can run multiple jobs in paralle' in the stored markdown"

> pg_cron can run multiple jobs in parallel, but only one instance of each specific job at a time. If a second instance is triggered before the first finishes, it’s queued and starts as soon as the first one completes.

## Passage 2
- locator: "passage starting 'By default, the pg_cron background worke' in the stored markdown"

> By default, the pg_cron background worker expects its metadata tables to be created in the "postgres" database. However, you can configure this by setting the `cron.database_name`

## Passage 3
- locator: "passage starting 'The records in the table are not cleaned' in the stored markdown"

> The records in the table are not cleaned automatically, but every user that can schedule cron jobs also has permission to delete their own `cron.job_run_details`

## Passage 4
- locator: "passage starting "SELECT cron.schedule('delete-job-run-det" in the stored markdown"

> SELECT cron.schedule('delete-job-run-details', '0 12 * * *', $$DELETE FROM cron.job_run_details WHERE end_time < now() - interval '7 days'$$);

## Passage 5
- locator: "passage starting '-- Delete old cron.job_run_details recor' in the stored markdown"

> -- Delete old cron.job_run_details records of the current user every day at noon

## Passage 6
- locator: "passage starting 'Alternatively, pg_cron can be configured' in the stored markdown"

> Alternatively, pg_cron can be configured to use background workers. In that case, the number of concurrent jobs is limited by the `max_worker_processes`

## Passage 7
- locator: "passage starting 'in postgresql.conf. Note that pg_cron do' in the stored markdown"

> in postgresql.conf. Note that pg_cron does not run any jobs as a long a server is in hot standby mode, but it automatically starts when the server is promoted.

## Passage 8
- locator: "passage starting 'Especially when you have jobs that run e' in the stored markdown"

> Especially when you have jobs that run every few seconds, it can be a good idea to clean up regularly, which can easily be done using pg_cron itself:

## Passage 9
- locator: "passage starting 'After restarting PostgreSQL, you can cre' in the stored markdown"

> After restarting PostgreSQL, you can create the pg_cron functions and metadata tables using `CREATE EXTENSION pg_cron`

## Passage 10
- locator: "passage starting 'To start the pg_cron background worker, ' in the stored markdown"

> To start the pg_cron background worker, you need to add pg_cron to `shared_preload_libraries`

## Passage 11
- locator: "passage starting '# required to load pg_cron background wo' in the stored markdown"

> # required to load pg_cron background worker on start-up

## Claim

pg_cron runs SQL on a schedule inside the database, with a job table and a history view.

## Stop

Nothing about overlapping-run protection beyond PostgreSQL's own.
