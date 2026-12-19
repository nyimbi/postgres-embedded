# src-pg-shutdown

- title: PostgreSQL documentation: Shutting Down the Server
- publisher: PostgreSQL Global Development Group
- url: https://www.postgresql.org/docs/current/server-shutdown.html
- fetched: 2026-12-18
- sha256: 1eb314ce76a99f584edd0b6798f40e9e458d23bae2f6e27474be8d3cd8fdb73e
- conversion: trafilatura 2.0 (markdown)

## Passage 1
- locator: "passage starting 'This is the *Smart Shutdown* mode. After' in the stored markdown"

> This is the *Smart Shutdown* mode. After receiving SIGTERM, the server disallows new connections, but lets existing sessions end their work normally. It shuts down only after all of the sessions terminate. If the server is in recovery when a smart shutdown is requested, recovery and streaming replication will be stopped only after all regular sessions have terminated.

## Passage 2
- locator: "passage starting 'This is the *Immediate Shutdown* mode. T' in the stored markdown"

> This is the *Immediate Shutdown* mode. The server will send SIGQUIT to all child processes and wait for them to terminate. If any do not terminate within 5 seconds, they will be sent SIGKILL. The supervisor server process exits as soon as all child processes have exited, without doing normal database shutdown processing. This will lead to recovery (by replaying the WAL log) upon next start-up. This is recommended only in emergencies.

## Claim

A smart shutdown refuses new connections and waits for existing sessions; fast and immediate modes trade that patience for speed.

## Stop

Nothing about supervisor loops or process managers.
