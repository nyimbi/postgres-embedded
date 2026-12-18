# src-cron-pgcron

- title: pg_cron README
- publisher: Citus Data
- url: https://github.com/citusdata/pgcron
- fetched: 2026-12-18
- sha256: fb58c63d9b5c01ec184a7d5107e12ad5603b6ea481562d567cb90dccd2fd16c1
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'pg_cron' selected from the stored markdown (passage 1)"

> pg_cron can run multiple jobs in parallel, but only one instance of each specific job at a time. If a second instance is triggered before the first finishes, it’s queued and starts as soon as the first one completes.

## Passage 2
- locator: "keyword 'pg_cron' selected from the stored markdown (passage 2)"

> By default, the pg_cron background worker expects its metadata tables to be created in the "postgres" database. However, you can configure this by setting the `cron.database_name`

## Claim

pg_cron runs SQL on a schedule inside the database, with a job table and a history view.

## Stop

Nothing about overlapping-run protection beyond PostgreSQL's own.
