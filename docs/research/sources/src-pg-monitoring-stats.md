# src-pg-monitoring-stats

- title: PostgreSQL documentation: Monitoring Database Activity
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/monitoring-stats.html
- fetched: 2026-12-18
- sha256: 41d38c4b0c9e9346c3c9aebbfcd695740b1923dba05c4a5b36366aeaff9f4b11
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'pg_stat_activity' selected from the stored markdown (passage 1)"

> SELECT a.pid, a.wait_event, w.description FROM pg_stat_activity a JOIN pg_wait_events w ON (a.wait_event_type = w.type AND a.wait_event = w.name) WHERE a.wait_event IS NOT NULL AND a.state = 'active'; -[ RECORD 1 ]------------------------------------------------------------------ pid | 686674 wait_event | WALInitSync description | Waiting for a newly initialized WAL file to reach durable storage

## Passage 2
- locator: "keyword 'pg_stat_activity' selected from the stored markdown (passage 2)"

> Other ways of looking at the statistics can be set up by writing queries that use the same underlying statistics access functions used by the standard views shown above. For details such as the functions' names, consult the definitions of the standard views. (For example, in psql you could issue `\d+ pg_stat_activity`

## Claim

PostgreSQL exposes live server activity (sessions, waits, I/O) through pg_stat_activity and related statistics views.

## Stop

Nothing about alerting, dashboards or metric export.
