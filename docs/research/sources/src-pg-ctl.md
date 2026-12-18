# src-pg-ctl
- title: PostgreSQL documentation: pg_ctl
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/app-pg-ctl.html
- fetched: 2026-12-18
- sha256: 8eb07f567ec6f5849a84883a35a010d9dc1b5d46358146f5e1f0cd9d774560e0
- conversion: trafilatura 2.0 (markdown)
- locator: "keyword 'pg_ctl' selected from the stored markdown (passage 1)"
- locator: "keyword 'pg_ctl' selected from the stored markdown (passage 2)"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "method-supporting line selected from the stored markdown"
- locator: "line containing 'postmaster.pid' selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "benchmark-supporting line selected from the stored markdown"
- locator: "benchmark-supporting line selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "line containing 'status' selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "evidence-supporting line selected from the stored markdown"
- locator: "line containing 'postmaster.opts' selected from the stored markdown"

## Passage 1
- locator: "selected from the stored markdown"

> pg_ctl is a utility for initializing a PostgreSQL database cluster, starting, stopping, or restarting the PostgreSQL database server (postgres), or displaying the status of a running server. Although the server can be started manually, pg_ctl encapsulates tasks such as redirecting log output and properly detaching from the terminal and process group. It also provides convenient options for controlled shutdown.

## Passage 2
- locator: "selected from the stored markdown"

> mode checks whether a server is running in the specified data directory. If it is, the server's PID and the command line options that were used to invoke it are displayed. If the server is not running, pg_ctl returns an exit status of 3. If an accessible data directory is not specified, pg_ctl returns an exit status of 4.

## Passage 3
- locator: "selected from the stored markdown"

> command-line options, or changing configuration-file options that cannot be changed without restarting the server. If relative paths were used on the command line during server start, `restart`

## Passage 4
- locator: "selected from the stored markdown"

> option. “Smart” mode disallows new connections, then waits for all existing clients to disconnect. If the server is in hot standby, recovery and streaming replication will be terminated once all clients have disconnected. “Fast” mode (the default) does not wait for clients to disconnect. All active transactions are rolled back and clients are forcibly disconnected, then the server is shut down. “Immediate” mode will abort all server processes immediately, without a clean shutdown. This choice will lead to a crash-recovery cycle during the next server start.

## Passage 5
- locator: "selected from the stored markdown"

> on Windows). On Unix-like systems, by default, the server's standard output and standard error are sent to pg_ctl's standard output (not standard error). The standard output of pg_ctl should then be redirected to a file or piped to another process such as a log rotating program like rotatelogs; otherwise `postgres`

## Passage 6
- locator: "selected from the stored markdown"

> . Note that this only controls messages sent from pg_ctl itself; once started, the server will use the event source specified by its event_source parameter. Should the server fail very early in startup, before that parameter has been set, it might also log using the default event source name `PostgreSQL`

## Passage 7
- locator: "selected from the stored markdown"

> repeatedly checks the server's PID file, sleeping for a short amount of time between checks. Startup is considered complete when the PID file indicates that the server is ready to accept connections. Shutdown is considered complete when the server removes the PID file. `pg_ctl`

## Passage 8
- locator: "selected from the stored markdown"

> pg_ctl examines this file in the data directory to determine whether the server is currently running.

## Passage 9
- locator: "selected from the stored markdown"

> might fail unless pg_ctl is executed in the same current directory as it was during server start.

## Passage 10
- locator: "selected from the stored markdown"

> Attempt to allow server crashes to produce core files, on platforms where this is possible, by lifting any soft resource limit placed on core files. This is useful in debugging or diagnosing problems by allowing a stack trace to be obtained from a failed server process.

## Passage 11
- locator: "selected from the stored markdown"

> will write its output to the controlling terminal (from the background) and will not leave the shell's process group. On Windows, by default the server's standard output and standard error are sent to the terminal. These default behaviors can be changed by using `-l`

## Passage 12
- locator: "selected from the stored markdown"

> `postmaster.pid`

## Passage 13
- locator: "selected from the stored markdown"

> mode shuts down the server that is running in the specified data directory. Three different shutdown methods can be selected with the `-m`

## Passage 14
- locator: "selected from the stored markdown"

> mode commands the standby server that is running in the specified data directory to end standby mode and begin read-write operations.

## Passage 15
- locator: "selected from the stored markdown"

> Append the server log output to * filename*. If the file does not exist, it is created. By default, only the cluster owner can access the log file. If group access is enabled in the cluster, users in the same group as the cluster owner can also read it.

## Passage 16
- locator: "selected from the stored markdown"

> mode creates a new PostgreSQL database cluster, that is, a collection of databases that will be managed by a single server instance. This mode invokes the `initdb`

## Passage 17
- locator: "selected from the stored markdown"

> `pg_ctl: server is running (PID: 13718) /usr/local/pgsql/bin/postgres "-D" "/usr/local/pgsql/data" "-p" "5433" "-B" "128"`

## Passage 18
- locator: "selected from the stored markdown"

> exits with a nonzero exit status. But note that the operation might continue in the background and eventually succeed.

## Passage 19
- locator: "selected from the stored markdown"

> Restarting the server is almost equivalent to stopping the server and starting it again, except that by default, `pg_ctl`

## Passage 20
- locator: "selected from the stored markdown"

> pg_ctl — initialize, start, stop, or control a PostgreSQL server

## Passage 21
- locator: "selected from the stored markdown"

> If this file exists in the data directory, pg_ctl (in `restart`

## Passage 22
- locator: "selected from the stored markdown"

> `postmaster.opts`

## Passage 23
- locator: "evidence-supporting line selected from the stored markdown"

> saves and reuses the command line options that were passed to the previously-running instance. To restart the server using the same options as before, use:

## Passage 24
- locator: "evidence-supporting line selected from the stored markdown"

> , etc.). This allows changing configuration-file options that do not require a full server restart to take effect.

## Claim

pg_ctl starts, stops, restarts and reports the status of a PostgreSQL server, with stop modes and a wait option.

## Stop

No supervisor or crash-recovery guarantees beyond the documented modes.
