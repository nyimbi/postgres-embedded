# src-pg-monitoring-stats
- title: PostgreSQL documentation: Monitoring Database Activity
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/monitoring-stats.html
- fetched: 2026-12-18
- sha256: 41d38c4b0c9e9346c3c9aebbfcd695740b1923dba05c4a5b36366aeaff9f4b11
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'pg_stat_activity' selected from the stored markdown (passage 1)"
- locator: "keyword 'pg_stat_activity' selected from the stored markdown (passage 2)"

## Passage 1
- locator: "selected from the stored markdown"

> SELECT a.pid, a.wait_event, w.description FROM pg_stat_activity a JOIN pg_wait_events w ON (a.wait_event_type = w.type AND a.wait_event = w.name) WHERE a.wait_event IS NOT NULL AND a.state = 'active'; -[ RECORD 1 ]------------------------------------------------------------------ pid | 686674 wait_event | WALInitSync description | Waiting for a newly initialized WAL file to reach durable storage

## Passage 2
- locator: "selected from the stored markdown"

> Other ways of looking at the statistics can be set up by writing queries that use the same underlying statistics access functions used by the standard views shown above. For details such as the functions' names, consult the definitions of the standard views. (For example, in psql you could issue `\d+ pg_stat_activity`

## Passage 3
- locator: "method-supporting line selected from the stored markdown"

> set of views are useful for determining the effectiveness of the buffer cache. They can be used to calculate a cache hit ratio. Note that while PostgreSQL's I/O statistics capture most instances in which the kernel was invoked in order to perform I/O, they do not differentiate between data which had to be fetched from disk and that which already resided in the kernel page cache. Users are advised to use the PostgreSQL statistics views in combination with operating system utilities for a more complete picture of their database's I/O performance.

## Passage 4
- locator: "method-supporting line selected from the stored markdown"

> Some of the information in the dynamic statistics views shown in Table 27.1 is security restricted. Ordinary users can only see all the information about their own sessions (sessions belonging to a role that they are a member of). In rows about other sessions, many columns will be null. Note, however, that the existence of a session and its general properties such as its sessions user and database are visible to all users. Superusers and roles with privileges of built-in role `pg_read_all_stats`

## Claim

PostgreSQL exposes live server activity (sessions, waits, I/O) through pg_stat_activity and related statistics views.

## Stop

Nothing about alerting, dashboards or metric export.
