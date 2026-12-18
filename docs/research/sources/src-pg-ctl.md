# src-pg-ctl

- title: PostgreSQL documentation: pg_ctl
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pg-ctl.html
- fetched: 2026-12-18
- sha256: 8eb07f567ec6f5849a84883a35a010d9dc1b5d46358146f5e1f0cd9d774560e0
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "keyword 'pg_ctl' selected from the stored markdown (passage 1)"

> pg_ctl is a utility for initializing a PostgreSQL database cluster, starting, stopping, or restarting the PostgreSQL database server (postgres), or displaying the status of a running server. Although the server can be started manually, pg_ctl encapsulates tasks such as redirecting log output and properly detaching from the terminal and process group. It also provides convenient options for controlled shutdown.

## Passage 2
- locator: "keyword 'pg_ctl' selected from the stored markdown (passage 2)"

> mode checks whether a server is running in the specified data directory. If it is, the server's PID and the command line options that were used to invoke it are displayed. If the server is not running, pg_ctl returns an exit status of 3. If an accessible data directory is not specified, pg_ctl returns an exit status of 4.

## Claim

pg_ctl starts, stops, restarts and reports the status of a PostgreSQL server, with stop modes and a wait option.

## Stop

No supervisor or crash-recovery guarantees beyond the documented modes.
