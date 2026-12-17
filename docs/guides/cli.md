# Command line

```console
$ python -m postgres_embedded --print-uri          # start a throwaway server, print, exit
postgresql://postgres:@/postgres?host=/var/folders/...

$ python -m postgres_embedded ./pgdata --database app --json
{"uri": "...", "pgdata": "...", "pid": 12345, "database": "app", "version": "18.6"}

$ eval "$(python -m postgres_embedded --env)"      # export PGHOST, PGPORT, ...
$ psql -c 'select 1'
```

Without `--print-uri` the command stays in the foreground until `SIGINT` or
`SIGTERM`, then shuts the server down: a database service step for CI, or a
local database with no Docker.

| flag | meaning |
|---|---|
| `pgdata` (positional) | data directory; omitted means a throwaway cluster |
| `--config KEY=VALUE` | a server setting; repeatable |
| `--extension NAME` | enable at start, preloading if needed; repeatable |
| `--database NAME` | create it if missing and point the URI at it |
| `--port`, `--host` | as in `get_server()` |
| `--cleanup-mode MODE` | as in `get_server()` |
| `--ready-file PATH` | write the URI to PATH once the server is up |
| `--check` | exit with `pg_isready`'s status |
| `--follow-log` | stream the server log to stderr |
| `--json`, `--env`, `--print-uri` | output formats |
