# postgres-embedded

PostgreSQL server binaries as a pip-installable wheel — with PostGIS,
pgRouting, Apache AGE, pgvector and 50+ extensions — plus a small Python layer
that runs `initdb`, starts and stops the server, and hands you a connection
URI. No system PostgreSQL, no root, no Docker.

Machine-readable summary for implementing agents: [`llms.txt`](llms.txt).

## Install

Download the wheel for your platform from
[GitHub Releases](https://github.com/nyimbi/postgres-embedded/releases) and
install it:

```console
pip install postgres_embedded-18.6.4-py3-none-macosx_11_0_arm64.whl
```

The file is `postgres_embedded-<version>-py3-none-<platform>.whl`, one per
platform. The Linux wheels are tagged with the manylinux image they are built
in -- `manylinux_2_28` for x86_64 and aarch64, `manylinux_2_31` for armv7l --
so pip refuses them on a system with an older glibc instead of installing a
wheel that fails at load time.

A wheel carries PostgreSQL and every extension listed below; nothing is
compiled on install. PyPI publication is pending, after which
`pip install postgres-embedded` is the short form.

Extras: `[connect]` adds psycopg 3 for `pg.connect()`; `[test]` adds pytest,
psycopg2, SQLAlchemy and sqlalchemy-utils.

### Installing from a git checkout does not work

The binaries live in `src/postgres_embedded/pginstall`, which is a build
artifact and deliberately not in the repository (89 MB, and platform-specific).
So

```console
pip install "git+https://github.com/nyimbi/postgres-embedded.git"
```

installs the Python layer alone — about 276 KB — and `get_server()` then fails
with *"PostgreSQL binaries are missing"*. To build from source:

```console
git clone https://github.com/nyimbi/postgres-embedded
cd postgres-embedded
make            # ~20 minutes; needs a C toolchain, bison, flex and cmake
pip install .
```

`make` builds the tree in place, so `pip install -e .` also works afterwards
for development.

```python
import postgres_embedded

with postgres_embedded.get_server() as pg:
    print(pg.get_uri())     # postgresql://postgres:@/postgres?host=/tmp/...
    pg.create_extension("pgvector")
```

## Quick start

**A throwaway cluster** (created in the temp directory, deleted on exit):

```python
with postgres_embedded.get_server() as pg:
    ...
```

**A persistent one** (kept, stopped on exit):

```python
with postgres_embedded.get_server("/var/lib/app/pgdata") as pg:
    ...
```

Calling `get_server()` again in the same process returns the **same** throwaway
server -- an application with several libraries embedding PostgreSQL should
not run several postmasters. `get_server(isolated=True)` gives a call its own
cluster, as every call used to.

`get_server()` returns a server that has already been initialised and started,
and that stops — or is deleted — when the last handle in every process is
closed. The directory passed in is created, if needed, and tightened to `0700`
on POSIX; a non-empty directory that is not a PostgreSQL data directory, or one
initialised by a different PostgreSQL major, raises instead of being touched.

`cleanup_mode` controls the ending: `'auto'` (default) means *delete* for a
throwaway server and *stop* when you named a directory, `'stop'` leaves the data
directory in place, `'delete'` removes it, `None` leaves the server running.

## pytest

Installing the package registers fixtures automatically — there is nothing to
import and no `conftest.py` to write:

```python
def test_orders(pg_conn):
    pg_conn.execute("create table orders (id int)")
    pg_conn.execute("insert into orders values (1)")
    assert pg_conn.execute("select count(*) from orders").fetchone() == (1,)
```

| fixture | scope | what it is |
|---|---|---|
| `pg` | session | the `PostgresServer` |
| `pg_uri` | session | connection URI for the default database |
| `pg_database` | function | a fresh database, dropped afterwards |
| `pg_conn` | function | a DBAPI connection to that database, rolled back and closed |

Each test gets its own database, cloned from `template0` in tens of
milliseconds, so tests stay isolated without paying for a cluster start. The
server itself is shared for the whole session, and still honours the
process-wide handle count.

Options:

```
--pgdata=PATH           use this cluster instead of a temporary one
--pg-cleanup-mode=...   auto (default), stop, delete, none
--pg-config=K=V         a PostgreSQL setting applied at start; repeatable
--pg-extension=NAME     enable this extension once per session; repeatable
--pg-template-extension=NAME
                        install this extension into a template that every
                        test database is cloned from; repeatable
--pg-port=PORT          TCP port for the session server
--pg-host=HOST          listen on HOST (TCP) instead of a Unix socket
--pg-dump-on-failure=DIR
                        write pg_dumpall output and the log tail when a test fails
```

`--pg-extension` preloads what needs preloading, so
`pytest --pg-extension=pgvector --pg-extension=pg_cron` is enough.

`--pg-template-extension` is the per-test form: the extension is installed once
into a template database, and each test's database is a file copy of it. With
PostGIS, pgvector and h3 that copy costs about 190 ms against 50 ms for a clean
template, so use it when the extension is what a test needs rather than
installing into one shared database.

`pg_conn` needs a driver — `pip install 'postgres-embedded[connect]'` pulls in
psycopg 3; psycopg2 works too.

## Server settings

Anything in `postgresql.conf` can be set at start, which is what extensions with
a background worker or a preload requirement need:

```python
with postgres_embedded.get_server(
    preload=["pg_cron", "pg_stat_kcache"],     # merged into shared_preload_libraries
    config={"max_connections": "200", "fsync": "off"},
) as pg:
    pg.create_extension("pg_cron")
```

`preload=` resolves project names the same way `create_extension` does, so
aliases work and you do not have to know the GUC.

Settings take effect at start; asking for different ones on an already-open
server raises rather than being silently ignored. Use `pg.reload()` for
settings that do not need a restart, `pg.restart()` when they do, or
`pg.reconfigure(max_connections=200)` to change them and restart in one call.

### Listening on TCP

A POSIX server uses a Unix socket and no TCP port. To reach it from another
container or a GUI client:

```python
with postgres_embedded.get_server(host="127.0.0.1", port=5433) as pg:
    pg.get_uri()     # postgresql://postgres:@127.0.0.1:5433/postgres
```

The port is range-checked and refused with a clear error if something already
holds it. `socket_dir=` chooses where the Unix socket lives when the default
path is too long for `sun_path`.

### Cluster creation options

`initdb` options apply when this call creates the cluster, and are ignored on an
existing one:

```python
with postgres_embedded.get_server(
    locale="C",          # deterministic sort order, independent of $LANG
    checksums=True,      # data checksums
    encoding="utf8",
    auth="trust",        # the default; scram-sha-256 if you need passwords
) as pg:
    ...
```

Without `locale`, sorting and text index behaviour are inherited from the
caller's `LANG`, so a laptop and a CI runner can order rows differently. Pass
`locale="C"` when a test asserts on order.

## Users and authentication

The default is `trust` on the Unix socket: whoever can open it is the superuser.
That is the right default for a laptop and the wrong one for anything else.
Password authentication needs a password at `initdb` time, which is why `auth`
alone is not enough:

```python
with postgres_embedded.get_server(
    "/srv/app/pgdata",
    auth="scram-sha-256",
    password=os.environ["PG_SUPERUSER_PASSWORD"],
) as pg:
    pg.create_user("app", password=os.environ["PG_APP_PASSWORD"], createdb=True)
    pg.add_hba_entry(address="127.0.0.1/32", method="scram-sha-256")
    print(pg.hba_lines()[-1])     # host all all 127.0.0.1/32 scram-sha-256
```

`get_uri()`, `get_dsn()` and `env()` all carry the password, so `psql` and the
drivers work unchanged.

The generated `pg_hba.conf` trusts every local connection, replication ones
included, and this build has no TLS. That is fine on a Unix socket or loopback
and wrong as soon as `host=` widens the listener: use `auth='scram-sha-256'`
with a password, add rules with `add_hba_entry()`, and keep the server local. Passwords reach `initdb` through a `--pwfile` and reach
`ALTER ROLE` as a psql variable, never as interpolated SQL or a command-line
argument.

Listening beyond loopback with `trust` logs a warning, because this build has no
TLS (`--without-openssl`): anything that can reach the port would be superuser
over a plaintext connection. Keep it on the socket or on loopback unless you
know that is what you want.

## Working with the server

```python
pg.get_uri()                       # postgresql://...
pg.get_uri(database="app")         # a specific database
pg.get_uri(driver="psycopg2")      # postgresql+psycopg2://..., for SQLAlchemy
pg.get_pid()
pg.start(); pg.stop(); pg.restart(); pg.reload()

pg.psql("select 1")                # SQL through the bundled psql
pg.psql("...", database="app", tuples_only=True, on_error_stop=True)

pg.connect()                       # DBAPI connection (psycopg 3, then psycopg2)
pg.create_database("app"); pg.drop_database("app")
pg.database_exists("app")
with pg.new_database() as db:      # Database: .name, .uri, .connect(), .psql()
    ...

pg.rows("select id, name from t where id > %s", )   # (psql variables via variables=)
pg.execute("insert into t values (%s)", (1,))       # cached connection, needs [connect]
with pg.transaction() as cur:                       # commit, or roll back on error
    cur.execute("insert into t values (%s)", (2,))
pg.metrics()                                       # Prometheus text
pg.dump("app.dump", database="app")            # bundled pg_dump
pg.restore("app.dump", database="app")         # bundled pg_restore, or psql for .sql
pg.dump_sql()                                  # the same dump, as a string
pg.load_sql(sql); pg.execute_file("seed.sql")
pg.dumpall("cluster.sql")                      # every database, plus roles

pg.installed_extensions()                      # {'plpgsql': '1.0', 'vector': '0.8.6'}
pg.info()                                      # version, port, socket, pid, databases
pg.get_dsn()                                   # libpq key=value form
pg.env()                                       # PG* variables for psql, alembic, django
pg.log_text(); pg.log_tail(50); pg.log_path    # the server log
```

`postgres_embedded.list_servers()` returns the servers open in this process.

Identifier and value handling is not string interpolation: database names are
quoted (and percent-encoded into the URI) and settings are validated, so a name
containing quotes or a semicolon is a name, not SQL.

## Command line

```console
$ python -m postgres_embedded --print-uri
postgresql://postgres:@/postgres?host=/var/folders/...

$ python -m postgres_embedded ./pgdata --database app --json
{"uri": "...", "pgdata": "...", "pid": 12345, "database": "app", "version": "18.6"}
```

```console
$ eval "$(python -m postgres_embedded --env)"   # exports PGHOST/PGPORT/...
$ psql -c 'select 1'
```

`--ready-file PATH` writes the URI once the server is up (for a CI wait step),
`--check` exits with `pg_isready`'s status, and `--follow-log` streams the server
log to stderr while it runs. Without `--print-uri` it stays in the foreground
until `SIGINT`/`SIGTERM`, then shuts the server down — a service step for CI, or a local database with no
Docker in sight. `--extension NAME` enables extensions at start, and `--port` /
`--host` mirror the Python parameters.

## Running for a long time

A process that starts this once and runs for years needs a few things a test
does not. `profile="durable"` turns them on:

```python
with postgres_embedded.get_server("/srv/app/pgdata", profile="durable") as pg:
    ...
```

It sets log rotation (`logging_collector`, daily or 100 MB, into `pgdata/pg_log`
— an unbounded `pgdata/log` is the ordinary way a long-lived server fills the
disk), explicit `fsync` / `full_page_writes` / `synchronous_commit`,
`restart_after_crash`, data checksums and `locale="C"`. Explicit arguments
still win, and `config=` overrides any of it.

`locale` deserves the emphasis: without it, sort order and text index behaviour
are inherited from the caller's `LANG`, so a glibc upgrade can change how text
compares under indexes that were built with the old rules. `locale="C"` is byte
order, which no OS upgrade ever redefines.

### Health

```python
pg.health()
# {'running': True, 'ready': True, 'pid': 123, 'port': 5432, 'version': '18.6',
#  'uptime_seconds': 86400, 'connections': 4, 'disk_free_mb': 51234,
#  'disk_used_percent': 61.2, 'log_size_mb': 3.4}
```

Cheap enough for a timer. Watch `disk_used_percent` and `log_size_mb`: a full
disk turns into a `PANIC`, and the recovery needs the space that is missing.

### Backups, and proof they restore

```python
backup = pg.backup("/srv/backups", retention=7)   # one dump per database + roles
pg.verify_backup(backup)                          # restores into a throwaway cluster
                                                  # -> {'app': 42, 'postgres': 12}  (tables)
```

`verify_backup` is the point: it restores the set into a temporary cluster and
reports what came back. A backup nobody restored is a hope.

`pg_amcheck` is bundled and reachable:

```python
pg.amcheck()          # structural check of the tables and indexes; slow, run on a schedule
```

### Checksums

PostgreSQL 18 enables data checksums by default, so a new cluster already has
them. A cluster created with `checksums=False` (or by an older build) can gain
them offline:

```python
postgres_embedded.checksums_enabled("/srv/app/pgdata")   # False
postgres_embedded.enable_checksums("/srv/app/pgdata")    # server must be stopped
```

### Point-in-time recovery

Logical backups lose everything since the last dump. WAL archiving does not:

```python
with postgres_embedded.get_server("/srv/app/pgdata") as pg:
    archive = pg.archive_to("/srv/wal")        # archive_mode=on, restarts
    base = pg.basebackup("/srv/base")          # physical base backup at t0
    ...                                        # the application runs
    # later, after a bad migration:
    restored = pg.restore_to_point(
        base, "2026-12-17 11:59:00+00",         # replay stops here
        pgdata="/srv/restored", archive_dir=archive)
```

`restore_to_point` copies the base backup, replays archived WAL up to the
timestamp, promotes, and returns the running server. `archive_to` writes
`archive_mode`/`archive_command` with `ALTER SYSTEM` and restarts, since
archive_mode only takes effect at start.

### Supervision and disk

`restart_after_crash` covers a crashed backend, not a postmaster that was
`SIGKILL`ed or OOM-killed. `supervise()` watches and restarts:

```python
with postgres_embedded.get_server(pgdata) as pg:
    pg.supervise(stop_event=shutdown, disk_threshold=90,
                 on_event=lambda event: print(event))
```

It emits `restart` and `disk_low` events; `pg.check_disk(threshold=90)`
returns `{'path', 'free_mb', 'used_percent', 'ok'}` for your own alerting.

### Moving to a new PostgreSQL major

The package version tracks the PostgreSQL major, so the day a `19.x` wheel
appears, existing data needs `pg_upgrade` — which drives *both* clusters, and a
wheel carries one of them. Keep the old wheel installed somewhere:

```python
postgres_embedded.upgrade_check("/srv/app/pgdata",
                                old_bindir="/opt/ep-18/pginstall/bin")  # dry run
new_pgdata = postgres_embedded.upgrade("/srv/app/pgdata",
                                       old_bindir="/opt/ep-18/pginstall/bin")
```

It refuses to run against a live server, a missing `old_bindir`, or the same
major version (that case wants `dumpall` + restore, not `pg_upgrade`), and it
copies rather than moves, so the old cluster stays readable if you abandon the
upgrade. The new cluster is initialised to match the old one's data-checksum
setting, which `pg_upgrade` requires, and both servers get a short socket
directory so a deep `pgdata` path cannot exceed the Unix socket limit.

This path is tested, not just guarded: CI builds PostgreSQL 17 on the macOS
lane and runs a real 17 -> 18.6 upgrade when `PG_OLD_BINDIR` points at another
major's `bin/` (locally: `PG_OLD_BINDIR=/path/to/pg17/bin pytest -k upgrade`).

While a cluster is open, the package stamps its version into
`pgdata/.postgres-embedded-version`. Upgrading the wheel underneath a *running*
server replaces the binaries it has mapped, so stop the server, upgrade, then
start: a mismatch is logged as a warning on the next start, not prevented.

## What ships in the wheel

- PostgreSQL server, client tools and contrib (`world-bin`, no PostgreSQL
  documentation); `--without-readline --without-icu`, no OpenSSL — the server
  listens on localhost or a Unix socket only.
- **pgvector** 0.8.6, **Apache AGE** (openCypher graph), and a tier of
  standalone PGXS extensions: `pg_cron`, `hypopg`, `pg_qualstats`,
  `pg_stat_kcache`, `rum`, `ip4r`, `semver`, `pgtap`, `pg_partman`,
  `pg_uuidv7` (timestamp-ordered UUIDs).
  `pg_cron`, `pg_stat_kcache`, `pg_stat_statements` and `pg_qualstats` need
  `shared_preload_libraries` — pass it through `config=` as above, or let
  `create_extension` tell you.
- **PostGIS** 3.6 (vector core) with **pgRouting** 3.8, **h3** 4.5, GEOS 3.14
  and PROJ 9.6. Raster, topology, SFCGAL, the address standardizer and the
  tiger geocoder are not built; `ST_Transform` works because the wheel carries
  `proj.db`, and GeoJSON works through a bundled json-c.

```python
with postgres_embedded.get_server() as pg:
    pg.psql("create extension postgis; create extension pgrouting;")
    pg.psql("create extension h3; create extension pg_uuidv7;")
    pg.psql("select ST_AsText(ST_Transform(ST_Point(13.4, 52.5), 4326, 3857));")
```

PostGIS and pgRouting are GPL-2.0+: see `THIRD_PARTY_NOTICES.md` if that
matters for what you ship.

Size, with all of the above (binaries stripped, PROJ grids excluded):

| wheel | download | installed |
|---|---|---|
| Linux armv7l | 21 MB | 64 MB |
| Linux x86_64 | 23 MB | 75 MB |
| Linux aarch64 | 23 MB | 96 MB |
| macOS arm64 | 20 MB | 71 MB |
| macOS x86_64 | 21 MB | 69 MB |
| Windows AMD64 | 30 MB | 98 MB |

The installed column is what `pip install` costs in a venv or an image layer.
CI prints both numbers for every platform.

## Extensions

What is bundled is a property of the wheel, so it can be read without starting
a server:

```python
import postgres_embedded

postgres_embedded.list_extensions()                        # {'age': '1.8.0', 'postgis': '3.6.4', ...}
postgres_embedded.has_extension('pgvector')                # True
postgres_embedded.get_extension_create_name('pgvector')    # 'vector'
```

`CREATE EXTENSION` takes the control filename, which is not always the name the
project goes by — pgvector installs `vector`, h3-pg installs `h3`. Both names
are accepted, in any case, and `create_extension` is idempotent by default:

```python
with postgres_embedded.get_server() as pg:
    pg.create_extension('pgvector')            # CREATE EXTENSION vector
    pg.create_extension('h3-pg')               # CREATE EXTENSION h3
    pg.psql('create schema if not exists gis;')
    pg.create_extension('postgis', schema='gis')
```

Extensions that have to be preloaded say which setting they need, rather than
relaying psql's `unrecognized configuration parameter`:

```text
ValueError: 'pg_cron' must be loaded before it can be enabled. Pass
config={'shared_preload_libraries': 'pg_cron'} to postgres_embedded.get_server();
it cannot be set on a running server.
```

Only the SQL a `CREATE EXTENSION` actually runs is shipped. Every extension is
pinned to a single version, so migration scripts — `postgis--ANY--3.6.4.sql`,
`pgrouting--2.6.3--3.8.0.sql` — describe upgrades from versions this package
never shipped. They are dropped at build time: 445 files, three quarters of the
extension tree by size.

Two consequences, both deliberate:

- `ALTER EXTENSION <name> UPDATE` has no path from a version this package never
  shipped. A cluster created by another PostgreSQL distribution, or a dump from
  one, is recreated rather than upgraded in place.
- Extensions that install *through* a migration chain — `earthdistance`,
  `hstore`, `pg_trgm`, `pg_cron` and most of contrib, which have no direct
  `<ext>--<version>.sql` — keep every script, because there the chain is the
  installation path.

## Scheduling jobs (pg_cron)

pg_cron's scheduler is one background worker bound to one database
(`cron.database_name`, `postgres` by default), and the extension refuses to be
enabled anywhere else:

```
ERROR:  can only create extension in database postgres
```

That includes `template1`, so it cannot be templated into every database.
Instead, jobs for other databases are dispatched through
`cron.schedule_in_database`, which `pg.schedule` picks for you:

```python
with postgres_embedded.get_server(preload=["pg_cron"]) as pg:
    pg.create_extension("pg_cron")
    pg.schedule("nightly", "0 3 * * *", "vacuum analyze", database="app")
    pg.scheduled_jobs(database="app")   # [{'jobid': '1', 'name': 'nightly', ...}]
    pg.unschedule("nightly")
```

`create_extension("pg_cron", database=...)` raises `ValueError` naming the
scheduler database rather than relaying pg_cron's message, and `schedule`
explains the missing preload if pg_cron is not enabled.

## Vector search and documents

pgvector ships in the wheel, and the Python layer can run the database side of
a store -> chunk -> embed -> search pipeline. The model runs in your
application: `bge-small-en-v1.5` (384 dims) is the sane starting point, and
HNSW indexes on `vector(n)` top out at **2000 dimensions** -- beyond that use
`halfvec` or Matryoshka truncation.

```python
import postgres_embedded as ep

with ep.get_server() as pg:
    pg.create_vector_store("documents", dimensions=384)   # vector + tsv + indexes
    pg.store_document(text=page.text, url=page.final_url, embedding=vector)
    pg.store_documents(more_rows)
    pg.semantic_search(query_vector, limit=5, where={"source": "docs"})
    pg.hybrid_search("turtle", query_vector, limit=5)      # RRF of text + vector
```

`embed_and_store(embedder, rows)` takes any `Callable[[list[str]], list[list[float]]]`
and checks the dimensions against the table before writing.

Downloading and chunking are stdlib helpers, no server needed:

```python
from postgres_embedded import fetch_page, fetch_sitemap, html_to_text, chunk_text

page = fetch_page(url, etag=previous.etag)      # 304 returns page.not_modified
urls = fetch_sitemap("https://example.com/sitemap.xml")
chunks = chunk_text(page.text, size=1200, overlap=200)
```

Apache AGE is bundled too, so a graph can live beside the vectors:

```python
pg.create_graph("social")
pg.cypher("social", "CREATE (:Person {name: 'ada'})-[:KNOWS]->(:Person {name: 'alan'})")
pg.cypher("social", "MATCH (p:Person) RETURN p.name", columns="(name agtype)")
pg.graph_labels("social")                      # {'Person': 2, 'KNOWS': 1, ...}
```

Filtered queries need `hnsw.iterative_scan = relaxed_order` on 0.8, or HNSW
silently returns fewer rows than match -- `semantic_search(where=...)` sets it
for you. Model shortlist, schema, index tuning and the binary-quantization
prefilter: [docs/vector-search.md](docs/vector-search.md).

## Building an extension against the wheel

The install tree is relocatable and carries `pg_config`, `pgxs.mk`, the server
headers and a `libpq` `.pc` file, so a third-party extension compiles against
the wheel with no system PostgreSQL:

```python
import subprocess, postgres_embedded

postgres_embedded.pg_config("pkglibdir")      # .../pginstall/lib
subprocess.run(["make", "USE_PGXS=1"], cwd="my_extension",
               env=postgres_embedded.pgxs_env(), check=True)
subprocess.run(["make", "install", "USE_PGXS=1"], cwd="my_extension",
               env=postgres_embedded.pgxs_env(), check=True)
```

`pgxs_env()` matters: `pgxs.mk` defaults `PG_CONFIG` to whatever `pg_config` is
first on `PATH`, which is the *system* PostgreSQL if one is installed. The
helper points it at the bundled binary and prefixes `PATH`.

`postgres_embedded.build_info()` reports the wheel version, the bundled
PostgreSQL version, the platform and the extension inventory in one dict —
enough for a bug report.

## Status

Early. This is a fork of
[embedded-postgres](https://github.com/kainpl/embedded-postgres) (Apache-2.0,
Copyright 2026 Valeriy V. Pushkar), which is itself derived from
[pgserver](https://github.com/orm011/pgserver). The fork exists because the two
projects now diverge on what a wheel should contain; see `NOTICE` for the full
attribution chain. What it adds:

- **the geo stack and 50+ extensions** in one artifact -- PostGIS, pgRouting,
  h3, Apache AGE, pg_cron, pg_partman and the rest -- where upstream ships
  PostgreSQL, contrib and pgvector only;
- **durability and identity APIs** (`profile='durable'`, `health()`,
  `backup()`/`verify_backup()`, `upgrade()`, scram users and HBA control);
- **32-bit ARM** and a macOS 11 floor next to the usual targets.

The goals that justify keeping it separate:

- **current PostgreSQL** (18.6 today), with minor releases picked up as they ship;
- **Linux aarch64 and armv7l** wheels next to x86_64, macOS and Windows;
- **one wheel per platform** (`py3-none-<platform>`) instead of one per Python version;
- **contrib** modules such as `pg_stat_statements` shipped alongside `pgvector`,
  **Apache AGE** (openCypher graph), and the PGXS tier above.

PostgreSQL 18.6 with the extensions above builds and passes the test suite on
six targets: Linux x86_64, aarch64 and armv7l, macOS 11+ arm64 and x86_64, and
Windows AMD64. armv7l (32-bit) runs the dependency-free smoke test instead of
the full suite. Released wheels are 22–32 MB compressed and 64–98 MB
installed; CI prints both numbers per target.

Wheels are attached to GitHub Releases for every target. PyPI publication is
pending: it needs a trusted publisher registered for this repository, and
until then `pip install postgres-embedded` resolves nothing.

## Windows and Administrator accounts

PostgreSQL's tools refuse to run with Administrator rights: `initdb`,
`pg_ctl` and `postgres` re-launch themselves with a *restricted token* in which
the Administrators group is deny-only. Any directory that is reachable only
through that group is then invisible to them — including the binaries
themselves. Since CPython 3.12.4, `tempfile.mkdtemp()` on Windows creates
exactly such directories (SYSTEM, Administrators and the owner; for an
administrator the owner *is* Administrators). Symptom:

```
invalid binary "...\postgres_embedded\pginstall\initdb.exe": Permission denied
initdb: error: program "postgres" is needed by initdb but was not found in the same directory as "initdb"
```

If you run as Administrator, keep the package and the data directory out of
`mkdtemp()`-created trees, or grant your user an explicit ACE
(`icacls <dir> /grant "%USERNAME%:(OI)(CI)F" /T`). Regular user accounts and
directories created with `os.mkdir()` / `python -m venv` are unaffected —
which is why an ephemeral `get_server()` creates its directory with `mkdir`.

## Versioning

The package version mirrors the bundled PostgreSQL release: `MAJOR.MINOR` are
PostgreSQL's, the third number counts this package's own revisions for that
PostgreSQL version. `18.6.0` is the first packaging of PostgreSQL 18.6.

## How it is built

`pgbuild/Makefile` downloads the sources (PostgreSQL, pgvector, AGE, the PGXS
extensions, and for the geo stack SQLite, libxml2, json-c, GEOS, PROJ, PostGIS,
Boost headers, pgRouting and h3), builds them with `configure`/`make` or CMake,
and installs the result into `src/postgres_embedded/pginstall/`. `cibuildwheel`
runs that build once per platform in CI and packages the tree into a wheel.
Nothing is compiled on the user's machine.

Build-time dependencies live in `pgbuild/deps/`, which never ships: only the
shared objects PostGIS loads at run time (`libgeos`, `libgeos_c`, `libproj`)
and `share/proj/proj.db` are copied into the shipped tree, and on macOS their
install names are rewritten to `@rpath` so the tree stays relocatable. PROJ's
grid files (~775 MB) are deliberately not shipped — without them `ST_Transform`
still handles every coordinate system defined analytically, but grid-shift
based transformations fall back to the plain ellipsoid.

PostGIS's configure flags keep the wheel to the vector core:
`--without-raster --without-topology --without-sfcgal
--without-address-standardizer --without-tiger --without-protobuf`.

`pgbuild/prune_install.py` closes the build: it removes the extension migration
scripts that cannot run against a cluster this package created, keeping the
control file and `<ext>--<default_version>.sql` that `CREATE EXTENSION` reads.
`PRUNE_MODE` chooses how much survives: `upgradable` (default) keeps every
script that leads into the shipped version, `minimal` keeps only the install
script, `full` keeps everything upstream installed. See [Extensions](#extensions).

Configure flags: `--without-readline --without-icu`. No OpenSSL — the server
is meant to listen on localhost or a Unix socket.

## License

Apache License 2.0 for this project's own code. The bundled PostgreSQL and
pgvector binaries are distributed under the PostgreSQL License. See `NOTICE`
and `THIRD_PARTY_NOTICES.md`.
