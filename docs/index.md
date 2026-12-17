# postgres-embedded

A real PostgreSQL 18.6 server, installed with pip. The wheel carries the
server, the client tools, contrib, PostGIS, pgRouting, h3, pgvector, Apache AGE,
pg_cron and the rest of a 57-extension set, already compiled. A small Python
layer runs `initdb`, starts the server, hands you a connection URI, and covers
what a long-running deployment needs: backups that are proven to restore,
point-in-time recovery, major-version upgrades and a supervisor loop.

It needs no system PostgreSQL, no Docker, no root access and no compiler on
the target machine.

```python
import postgres_embedded

with postgres_embedded.get_server() as pg:          # initdb + start, in a temp dir
    pg.create_extension("postgis")
    print(pg.rows("select postgis_full_version() as v")[0]["v"])
    print(pg.get_uri())                              # postgresql://postgres:@/postgres?host=/...
# stopped and deleted here
```

**Use it for** test suites that need the real database rather than SQLite or a
mock, desktop and CLI applications that ship their own database, notebooks and
local RAG pipelines (pgvector, full-text search and a graph in one process
tree), and small single-node services where a container runtime is unwanted.

**Do not use it for** a database other hosts reach over an untrusted network
(this build has no TLS), or as a substitute for a managed or replicated
PostgreSQL in production.

Machine-readable summary for coding agents: [`llms.txt`](https://github.com/nyimbi/postgres-embedded/blob/main/llms.txt).
